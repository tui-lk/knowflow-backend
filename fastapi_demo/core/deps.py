"""FastAPI 依赖：从请求头解析并校验 JWT。"""

import jwt as pyjwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from core.security import decode_access_token
from dao.users_dao import find_by_username

# auto_error=False：拿不到凭证时不抛，让我们自己抛 401，走统一错误格式
bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> str:
    """返回当前登录用户名；未登录/凭证无效时抛 401。"""
    if credentials is None:
        raise HTTPException(status_code=401, detail="未登录或缺少凭证")
    try:
        return decode_access_token(credentials.credentials)
    except pyjwt.PyJWTError:
        raise HTTPException(status_code=401, detail="凭证无效或已过期")


def get_current_user_id(
    username: str = Depends(get_current_user),
) -> int:
    """返回当前登录用户的不可变 id；文档/会话/检索都按它做归属过滤。"""
    user = find_by_username(username)
    if user is None:
        raise HTTPException(status_code=401, detail="用户不存在或凭证无效")
    return int(user["id"])
