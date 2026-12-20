from fastapi import APIRouter

from app.features.support import service
from app.features.support.schemas import ChatReply, ChatRequest


router = APIRouter(prefix="/support", tags=["support chatbot"])


@router.post("/chat", response_model=ChatReply)
async def chat(data: ChatRequest) -> ChatReply:
    answer = await service.ask_chatbot(data.message)
    return ChatReply(answer=answer)
