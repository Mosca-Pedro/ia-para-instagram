import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    EMAIL_REMETENTE = os.getenv("EMAIL_REMETENTE")
    SENHA_APP_EMAIL = os.getenv("SENHA_APP_EMAIL")
    EMAIL_DESTINATARIO = os.getenv("EMAIL_DESTINATARIO")

settings = Settings()

if not settings.OPENAI_API_KEY:
    raise ValueError("❌ ERRO: OPENAI_API_KEY não encontrada no arquivo .env!")