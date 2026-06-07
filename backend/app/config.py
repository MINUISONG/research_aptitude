from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    CLOVA_API_KEY: str
    CLOVA_API_URL: str = "https://clovastudio.stream.ntruss.com/testapp/v1/chat-completions/HCX-003"
    OLLAMA_URL: str = "http://localhost:11434"
    ALLOWED_ORIGINS: str = "http://localhost:8000"

    class Config:
        env_file = ".env"

settings = Settings()
