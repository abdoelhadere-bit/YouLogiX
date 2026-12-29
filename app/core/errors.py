from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class NotFoundError(Exception):
    """The requested item does not exist."""


class ConflictError(Exception):
    """The request conflicts with data already in the database."""


class ChatbotUnavailableError(Exception):
    """The support model could not be reached."""

class AuthenticationError(Exception):
    """The login credentials are invalid."""

class PermissionDeniedError(Exception):
    """The authenticated user does not have permission."""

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

    @app.exception_handler(AuthenticationError)
    async def authentication_error(request: Request, error: AuthenticationError):
        return JSONResponse(
            status_code=401,
            content={"detail": str(error)},
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.exception_handler(PermissionDeniedError)
    async def permission_denied_error(request: Request, error: PermissionDeniedError):
        return JSONResponse(status_code=403, content={"detail": str(error)},)
