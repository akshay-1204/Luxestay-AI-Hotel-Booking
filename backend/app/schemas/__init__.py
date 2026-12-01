from app.schemas.auth import (
    Token, TokenData, LoginRequest, CustomerRegister, HotelOwnerRegister, UserResponse
)
from app.schemas.customer import CustomerCreate, CustomerResponse
from app.schemas.owner import HotelOwnerCreate, HotelOwnerResponse
from app.schemas.hotel import HotelCreate, HotelUpdate, HotelResponse
from app.schemas.room import RoomCreate, RoomUpdate, RoomResponse, AvailabilityResponse
from app.schemas.booking import (
    BookingQuoteRequest, BookingQuoteResponse, BookingCreate,
    BookingCancelRequest, BookingResponse
)
from app.schemas.payment import (
    PaymentCreate, RazorpayOrderCreate, RazorpayOrderResponse,
    RazorpayVerifyRequest, PaymentResponse
)
from app.schemas.document import DocumentResponse
from app.schemas.admin import UserStatusUpdate, HotelApprovalUpdate, OwnerApprovalUpdate
from app.schemas.assistant import AssistantRequest, ApprovalRequest, AssistantResponse

__all__ = [
    "Token", "TokenData", "LoginRequest", "CustomerRegister", "HotelOwnerRegister", "UserResponse",
    "CustomerCreate", "CustomerResponse",
    "HotelOwnerCreate", "HotelOwnerResponse",
    "HotelCreate", "HotelUpdate", "HotelResponse",
    "RoomCreate", "RoomUpdate", "RoomResponse", "AvailabilityResponse",
    "BookingQuoteRequest", "BookingQuoteResponse", "BookingCreate", "BookingCancelRequest", "BookingResponse",
    "PaymentCreate", "RazorpayOrderCreate", "RazorpayOrderResponse", "RazorpayVerifyRequest", "PaymentResponse",
    "DocumentResponse",
    "UserStatusUpdate", "HotelApprovalUpdate", "OwnerApprovalUpdate",
    "AssistantRequest", "ApprovalRequest", "AssistantResponse",
]

