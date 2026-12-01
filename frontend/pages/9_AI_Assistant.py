import streamlit as st
import sys
from pathlib import Path

_frontend_dir = Path(__file__).resolve().parent.parent
if str(_frontend_dir) not in sys.path:
    sys.path.insert(0, str(_frontend_dir))

from utils.session import init_session
from utils.api_client import api_client
from components.navbar import render_navbar

st.set_page_config(page_title="AI Assistant", page_icon="🤖", layout="wide")
init_session()
render_navbar()

st.title("🤖 AI Hotel Assistant")
st.markdown("Search hotels, check room availability for your dates, calculate quotes, or inquire about cancellation policies.")

# Mode Selector
col1, col2 = st.columns([3, 2])
with col1:
    mode = st.radio(
        "Select Assistant Capability:",
        [
            "🏨 Hotel Assistant (Search, Pricing, Policies & Availability)",
            "🔄 LangGraph Booking Workflow (Human-in-the-Loop Reservation)",
            "📊 SQL Database Analyst (Admin / Database Queries)"
        ],
        horizontal=False
    )
with col2:
    if "SQL" in mode:
        st.info("💡 **SQL Mode:** Best for asking database statistics like *'How many bookings are confirmed?'* or *'What is the average room price?'*")
    elif "LangGraph" in mode:
        st.info("💡 **Workflow Mode:** Coordinates complete multi-step reservations with interactive approval buttons.")
    else:
        st.info("💡 **Hotel Assistant Mode:** Natural language search. Example: *'Find luxury hotels in Hyderabad for 20 and 21 November'* or *'What is the cancellation policy?'*")

st.divider()

def get_default_welcome(mode_str: str) -> str:
    if "LangGraph" in mode_str:
        return (
            "🔄 **LangGraph Booking Workflow Active**\n\n"
            "I coordinate multi-step hotel reservations with human-in-the-loop approvals.\n\n"
            "**Examples to try:**\n"
            "- *'Book hotel 1 for customer 1 from 2026-11-20 to 2026-11-22'*\n"
            "- *'Search hotels in Bengaluru'*\n"
            "- *'Cancel booking 1'*"
        )
    elif "SQL" in mode_str:
        return (
            "📊 **SQL Database Analyst Active**\n\n"
            "I can query and analyze the hotel database in real-time.\n\n"
            "**Examples to try:**\n"
            "- *'How many hotels and rooms are currently active?'*\n"
            "- *'What is the total revenue and confirmed bookings?'*\n"
            "- *'Show the average price per night across cities'*"
        )
    else:
        return (
            "🏨 **AI Hotel Assistant Active**\n\n"
            "I can help you search hotels, check real-time availability for dates, quote room rates with 20% advance calculation, and answer cancellation policies.\n\n"
            "**Examples to try:**\n"
            "- *'Hotels in Bengaluru on 20 and 21 November'*\n"
            "- *'What is the cancellation policy for Tech Park Executive Suites?'*"
        )

# When agent mode is changed, automatically start a new chat for that agent
if "active_agent_mode" not in st.session_state:
    st.session_state["active_agent_mode"] = mode
    st.session_state["chat_messages"] = [
        {"role": "assistant", "content": get_default_welcome(mode)}
    ]
elif st.session_state["active_agent_mode"] != mode:
    st.session_state["active_agent_mode"] = mode
    st.session_state["chat_messages"] = [
        {"role": "assistant", "content": get_default_welcome(mode)}
    ]
    st.session_state["pending_approval"] = None

if "pending_approval" not in st.session_state:
    st.session_state["pending_approval"] = None

# Chat Header with New Chat Button
col_chat_title, col_new_chat = st.columns([5, 1])
with col_chat_title:
    st.markdown(f"### 💬 Conversation with {mode.split('(')[0].strip()}")
with col_new_chat:
    if st.button("➕ New Chat", use_container_width=True, help="Clear chat history and start a fresh session"):
        st.session_state["chat_messages"] = [
            {"role": "assistant", "content": get_default_welcome(mode)}
        ]
        st.session_state["pending_approval"] = None
        st.rerun()

# Display existing messages
for msg in st.session_state["chat_messages"]:
    avatar = "👤" if msg["role"] == "user" else "🤖"
    with st.chat_message(msg["role"], avatar=avatar):
        st.write(msg["content"])

# If there is a pending human approval in LangGraph workflow
if st.session_state["pending_approval"]:
    approval = st.session_state["pending_approval"]
    thread_id = approval.get("thread_id")
    details = approval.get("details", {})
    
    with st.container():
        st.warning(f"⚠️ **Booking Approval Required** for session: `{thread_id}`")
        st.json(details)
        
        c_yes, c_no = st.columns(2)
        with c_yes:
            if st.button("✅ Approve Booking", key=f"appr_{thread_id}", type="primary"):
                try:
                    res = api_client.submit_approval(thread_id, approved=True)
                    st.session_state["pending_approval"] = None
                    st.session_state["chat_messages"].append({"role": "assistant", "content": res.get("response", "Booking approved.")})
                    st.rerun()
                except Exception as e:
                    st.error(f"Approval error: {e}")
        with c_no:
            if st.button("❌ Decline Booking", key=f"decl_{thread_id}"):
                try:
                    res = api_client.submit_approval(thread_id, approved=False)
                    st.session_state["pending_approval"] = None
                    st.session_state["chat_messages"].append({"role": "assistant", "content": "Booking was declined."})
                    st.rerun()
                except Exception as e:
                    st.error(f"Decline error: {e}")

# Chat Input
user_query = st.chat_input("Ask a question (e.g. 'Hotels in Hyderabad on 20 and 21 November')...")
if user_query:
    # Append user message
    st.session_state["chat_messages"].append({"role": "user", "content": user_query})
    with st.chat_message("user", avatar="👤"):
        st.write(user_query)

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Processing request..."):
            try:
                if "LangGraph" in mode:
                    res = api_client.ask_assistant(query=user_query)
                    bot_text = res.get("response", "Request processed.")
                    st.write(bot_text)
                    st.session_state["chat_messages"].append({"role": "assistant", "content": bot_text})
                    
                    if res.get("approval_required") and res.get("thread_id"):
                        st.session_state["pending_approval"] = {
                            "thread_id": res.get("thread_id"),
                            "details": res.get("details")
                        }
                        st.rerun()
                elif "SQL Database" in mode:
                    res = api_client.ask_sql_agent(query=user_query)
                    bot_text = res.get("response", "No response.")
                    st.write(bot_text)
                    st.session_state["chat_messages"].append({"role": "assistant", "content": bot_text})
                else:
                    # Default: Hotel Assistant (uses tool calling for availability, pricing, hotels, and policies)
                    res = api_client.ask_hotel_agent(
                        query=user_query,
                        messages=st.session_state["chat_messages"]
                    )
                    bot_text = res.get("response", "No response.")
                    st.write(bot_text)
                    st.session_state["chat_messages"].append({"role": "assistant", "content": bot_text})
            except Exception as err:
                err_msg = f"Error: {err}"
                st.error(err_msg)
                st.session_state["chat_messages"].append({"role": "assistant", "content": err_msg})
