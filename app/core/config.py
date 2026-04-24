from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "EN→HI Translator"
    version: str = "1.0.0"
    model_name: str = "Helsinki-NLP/opus-mt-en-hi"
    max_batch_size: int = 10

    class Config:
        env_file = ".env"

settings = Settings()