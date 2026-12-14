from fastapi import APIRouter, Depends

from core.deps import get_current_user
from dao.users_dao import find_by_username
from models.auth import LoginIn, RegisterIn, TokenOut, UserOut
from services.auth_service import login, register

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register_endpoint(data: RegisterIn):
    return register(data.username, data.password)


@router.post("/login", response_model=TokenOut)
def login_endpoint(data: LoginIn):
    return {"access_token": login(data.username, data.password)}


@router.get("/me", response_model=UserOut)
def me_endpoint(username: str = Depends(get_current_user)):
    return find_by_username(username)
