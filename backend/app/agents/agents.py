from datetime import datetime
from langchain.agents import create_agent
from langchain_community.utilities import SQLDatabase
from langchain_community.tools.sql_database.tool import QuerySQLDatabaseTool
from app.config import settings
from app.database import engine
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from app.tools.tools import search_hotels, check_availability, get_hotel_price, calculate_booking_cost
from app.tools.policy_tool import get_hotel_policy

_chat_model = None

def get_chat_model():
    global _chat_model
    if _chat_model is None:
        _chat_model = ChatNVIDIA(
            model=settings.LLM_MODEL,
            api_key=settings.NVIDIA_API_KEY,
            base_url=settings.BASE_URL
        )
    return _chat_model

class LazyChatModel:
    def invoke(self, *args, **kwargs):
        return get_chat_model().invoke(*args, **kwargs)

chat_model = LazyChatModel()

_hotel_agent = None

def get_hotel_agent():
    global _hotel_agent
    if _hotel_agent is None:
        now = datetime.now()
        current_year = now.year
        today_str = now.strftime("%Y-%m-%d")

        system_prompt = (
            f"You are a friendly, intelligent AI Hotel Booking Assistant. Today is {today_str} (Year: {current_year}).\n\n"
            "Your Responsibilities & Tools:\n"
            "1. Search hotels by city, location, or hotel name using `search_hotels(query)`.\n"
            "2. Check room availability for date ranges using `check_availability(hotel_id, check_in, check_out)` (dates must be YYYY-MM-DD).\n"
            "3. Look up per-night room prices using `get_hotel_price(hotel_id)`.\n"
            "4. Calculate total booking quotes and the 20% advance payment using `calculate_booking_cost(hotel_id, check_in, check_out, number_of_rooms)`.\n"
            "5. Answer cancellation and refund questions using `get_hotel_policy(query)`.\n\n"
            "Critical Conversation Rules:\n"
            "- Always remember context from previous turns in the conversation! If the user mentioned dates (e.g. '20 and 21 November') or a city/hotel (e.g. 'Bengaluru', 'Tech Park Executive Suites') in an earlier message, combine them!\n"
            f"- When a user specifies dates without a year (like '20 and 21 November'), format check_in as '{current_year}-11-20' and check_out as '{current_year}-11-21' (or '{current_year}-11-22').\n"
            "- As soon as you have both the hotel/city and the dates, IMMEDIATELY call your tools (`search_hotels` to find the hotel_id, then `check_availability` and `calculate_booking_cost`) and present the availability, total cost, and 20% advance clearly!\n"
            "- If the user specifies dates but has NOT yet named a hotel or city anywhere in the conversation, politely ask: 'Which hotel or city would you like to stay at on those dates?'\n"
            "- If the user names a hotel or city without dates, list the hotel(s) and ask what dates they plan to stay.\n"
            "- Communicate in natural, warm, conversational English. Never output raw SQL code, table schemas, or programming syntax."
        )

        _hotel_agent = create_agent(
            model=get_chat_model(),
            tools=[search_hotels, check_availability, get_hotel_price, calculate_booking_cost, get_hotel_policy],
            system_prompt=system_prompt
        )
    return _hotel_agent

class LazyHotelAgent:
    def invoke(self, *args, **kwargs):
        return get_hotel_agent().invoke(*args, **kwargs)

hotel_agent = LazyHotelAgent()

def build_read_only_sql_agent():
    """Create a read-only SQL query tool for database exploration."""
    database = SQLDatabase(
        engine,
        include_tables=["hotels", "customers", "hotel_owners", "rooms", "bookings", "payments"]
    )
    query_tool = QuerySQLDatabaseTool(db=database)
    return create_agent(
        model=get_chat_model(),
        tools=[query_tool],
        system_prompt=(
            "You are a read-only PostgreSQL data analyst assistant. "
            "Your role is to answer administrative questions about platform statistics (e.g., total confirmed bookings, count of registered hotels). "
            "Answer questions using read-only SELECT queries only. "
            "Never execute INSERT, UPDATE, DELETE, DROP, or data mutations. "
            "Explain your findings in clear, professional English rather than displaying raw SQL queries."
        )
    )
