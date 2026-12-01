from typing import Optional
from uuid import uuid4
from fastapi import APIRouter, HTTPException, Depends
from langgraph.types import Command
from app.schemas.assistant import AssistantRequest, ApprovalRequest, AssistantResponse
from app.workflow.workflow import graph
from app.agents.agents import get_hotel_agent, build_read_only_sql_agent, chat_model
from app.security.deps import oauth2_scheme
from app.security.jwt import decode_access_token
from app.database import SessionLocal

router = APIRouter(tags=["AI Assistant"])

@router.post("/assistant", response_model=AssistantResponse)
def assistant(payload: AssistantRequest, token: Optional[str] = Depends(oauth2_scheme)):
    thread_id = str(uuid4())
    customer_id = payload.customer_id
    if customer_id is None and token:
        try:
            token_data = decode_access_token(token)
            if token_data:
                uid = token_data.get("sub") or token_data.get("user_id")
                if uid:
                    with SessionLocal() as db:
                        from app.models.customer import Customer
                        cust = db.query(Customer).filter(Customer.user_id == int(uid)).first()
                        if cust:
                            customer_id = cust.id
        except Exception:
            pass

    initial = {
        "query": payload.query,
        "location": payload.location,
        "hotel_id": payload.hotel_id,
        "customer_id": customer_id,
        "booking_id": payload.booking_id,
        "check_in": payload.check_in,
        "check_out": payload.check_out,
        "number_of_rooms": payload.number_of_rooms
    }
    try:
        result = graph.invoke(initial, config={"configurable": {"thread_id": thread_id}})
        snapshot = graph.get_state({"configurable": {"thread_id": thread_id}})
        pending = bool(snapshot.tasks)
        interrupt_data = None
        if pending and snapshot.tasks[0].interrupts:
            interrupt_data = snapshot.tasks[0].interrupts[0].value
        return {
            "status": "approval_required" if pending else "completed",
            "response": result.get("response", "Request processed."),
            "thread_id": thread_id if pending else None,
            "approval_required": pending,
            "details": interrupt_data or {
                "results": result.get("results", []),
                "quote": result.get("quote")
            }
        }
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception as exc:
        raise HTTPException(500, f"Workflow failed: {exc}")

@router.post("/approvals/{thread_id}")
def submit_approval(thread_id: str, payload: ApprovalRequest):
    config = {"configurable": {"thread_id": thread_id}}
    try:
        result = graph.invoke(Command(resume={"approved": payload.approved}), config=config)
        snapshot = graph.get_state(config)
        pending = bool(snapshot.tasks)
        return {
            "status": "approval_required" if pending else "completed",
            "response": result.get("response", "Request processed."),
            "approval_required": pending,
            "details": result.get("results", [])
        }
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception as exc:
        raise HTTPException(500, f"Approval processing failed: {exc}")

@router.post("/hotel-agent")
def ask_hotel_agent(payload: AssistantRequest):
    try:
        agent = get_hotel_agent()
        
        # Build message history so the agent has full multi-turn memory
        if payload.messages:
            formatted_messages = []
            for m in payload.messages:
                role = "assistant" if m.get("role") in ["assistant", "ai"] else "user"
                content = str(m.get("content", ""))
                if content:
                    formatted_messages.append({"role": role, "content": content})
            if not formatted_messages or formatted_messages[-1]["content"] != payload.query:
                formatted_messages.append({"role": "user", "content": payload.query})
        else:
            formatted_messages = [{"role": "user", "content": payload.query}]

        result = agent.invoke({"messages": formatted_messages})
        return {"response": result["messages"][-1].content}
    except Exception as exc:
        # Fallback with explicit hotel assistant instructions
        try:
            prompt = (
                "System: You are a friendly hotel booking assistant. Respond politely in conversational English. "
                "Never write SQL statements or raw code.\n\n"
                f"Guest: {payload.query}\n"
                "Assistant:"
            )
            res = chat_model.invoke(prompt)
            return {"response": res.content}
        except Exception:
            raise HTTPException(500, str(exc))

@router.post("/sql-agent")
def ask_sql_agent(payload: AssistantRequest):
    try:
        agent = build_read_only_sql_agent()
        result = agent.invoke({"messages": [{"role": "user", "content": payload.query}]})
        return {"response": result["messages"][-1].content}
    except Exception as exc:
        raise HTTPException(500, str(exc))
