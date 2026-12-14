from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from core.exceptions import on_http_exception, on_unhandled_exception, on_validation_error
from core.logging import log_requests, setup_logging
from routers.ask import router as ask_router
from routers.auth import router as auth_router
from routers.chat import router as chat_router
from routers.demo import router as demo_router
from routers.documents import router as documents_router
from routers.order import router as order_router
from routers.rag import router as rag_router
from routers.search import router as search_router

setup_logging()

app = FastAPI()
app.middleware("http")(log_requests)
app.add_exception_handler(RequestValidationError, on_validation_error)
app.add_exception_handler(StarletteHTTPException, on_http_exception)
app.add_exception_handler(Exception, on_unhandled_exception)
app.include_router(search_router)
app.include_router(demo_router)
app.include_router(order_router)
app.include_router(ask_router)
app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(rag_router)
app.include_router(auth_router)
app.mount(
    "/ui",
    StaticFiles(directory=Path(__file__).resolve().parent / "static", html=True),
    name="ui",
)