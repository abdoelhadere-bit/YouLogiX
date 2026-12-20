import httpx

from app.core.config import settings
from app.core.errors import ChatbotUnavailableError


async def ask_chatbot(message: str) -> str:
    """Send a question to the support-client model used by customer-support-llm."""
    payload = {
        "model": settings.chatbot_model,
        "messages": [{"role": "user", "content": message}],
        "temperature": 0.2,
    }

    try:
        async with httpx.AsyncClient(
            timeout=settings.chatbot_timeout_seconds
        ) as client:
            response = await client.post(settings.chatbot_api_url, json=payload)
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as error:
        raise ChatbotUnavailableError(
            "The support chatbot is unavailable. Check its server and URL."
        ) from error
