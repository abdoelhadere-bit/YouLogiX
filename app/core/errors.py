from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class NotFoundError(Exception):
    """The requested item does not exist."""


class ConflictError(Exception):
    """The request conflicts with data already in the database."""


class ChatbotUnavailableError(Exception):
    """The support model could not be reached."""


def add_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    async def not_found_error(request: Request, error: NotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(error)})

    @app.exception_handler(ConflictError)
    async def conflict_error(request: Request, error: ConflictError):
        return JSONResponse(status_code=409, content={"detail": str(error)})

    @app.exception_handler(ChatbotUnavailableError)
    async def chatbot_error(request: Request, error: ChatbotUnavailableError):
        return JSONResponse(status_code=503, content={"detail": str(error)})
