from app.routers.auth import router as auth_router
from app.routers.hotels import router as hotels_router
from app.routers.rooms import router as rooms_router
from app.routers.bookings import router as bookings_router
from app.routers.payments import router as payments_router
from app.routers.documents import router as documents_router
from app.routers.assistant import router as assistant_router
from app.routers.admin import router as admin_router

__all__ = [
    "auth_router",
    "hotels_router",
    "rooms_router",
    "bookings_router",
    "payments_router",
    "documents_router",
    "assistant_router",
    "admin_router",
]

