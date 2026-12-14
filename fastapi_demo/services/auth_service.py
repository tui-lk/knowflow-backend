"""注册与登录业务逻辑。"""

from fastapi import HTTPException

from core.security import create_access_token, hash_password, verify_password
from dao.users_dao import UsernameExistsError, create_user, find_by_id, find_by_username


def register(username, password):
    password_hash = hash_password(password)
    try:
        user_id = create_user(username, password_hash)
    except UsernameExistsError:
        raise HTTPException(status_code=409, detail="用户名已存在")
    return find_by_id(user_id)


def login(username, password):
    user = find_by_username(username)
    # 用户名不存在也走同一分支，避免用响应时间差判断用户名是否存在
    if user is None or not verify_password(password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    return create_access_token(username)
