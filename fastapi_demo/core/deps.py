"""FastAPI 依赖：从请求头解析并校验 JWT。"""

import jwt as pyjwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from core.security import decode_access_token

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
