from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from core.exceptions import on_validation_error
from routers.demo import router as demo_router
from routers.order import router as order_router
from routers.ask import router as ask_router
from routers.documents import router as documents_router
from routers.chat import router as chat_router

app = FastAPI()
app.add_exception_handler(RequestValidationError, on_validation_error)
app.include_router(demo_router)
app.include_router(order_router)
app.include_router(ask_router)
app.include_router(documents_router)
app.include_router(chat_router)