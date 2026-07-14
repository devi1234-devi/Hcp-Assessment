from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    groq_api_key: str = ""
    database_url: str = "sqlite:///./crm_hcp.db"
    groq_model_primary: str = "gemma2-9b-it"
    groq_model_large: str = "llama-3.3-70b-versatile"

    class Config:
        env_file = ".env"


settings = Settings()
