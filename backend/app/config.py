from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Locate .env in backend directory or project root
_base_dir = Path(__file__).resolve().parent.parent
_env_file = _base_dir / ".env"
if not _env_file.exists():
    _env_file = _base_dir.parent / ".env"

class Settings(BaseSettings):
    LLM_MODEL: str = "nvidia/nemotron-3.5-super-vl-120b-a12b"
    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/hotel_booking_db"
    NVIDIA_API_KEY: str = ""
    BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    EMBEDDING_MODEL: str = "nvidia/nv-embedqa-e5-v5"

    # JWT & Auth
    SECRET_KEY: str = "hotel_booking_secret_key_super_secure_key_123456"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Razorpay Payment Gateway
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""
    RAZORPAY_WEBHOOK_SECRET: str = ""
    ADVANCE_PERCENT: int = 20

    model_config = SettingsConfigDict(env_file=str(_env_file), extra="ignore")

settings = Settings()
