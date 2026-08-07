import os
from langchain_google_genai import ChatGoogleGenerativeAI

IDENTITY_ENV_VAR = "GOOGLE_API_KEY"

from dotenv import load_dotenv
load_dotenv()


def _get_api_key() -> str:
    api_key = os.getenv(IDENTITY_ENV_VAR)
    if not api_key:
        raise RuntimeError(f"{IDENTITY_ENV_VAR} not found in environment.")
    return api_key


def load_model() -> ChatGoogleGenerativeAI:
    """Get authenticated Gemini model client."""
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        api_key=_get_api_key()
    )
