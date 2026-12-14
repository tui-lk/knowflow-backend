import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from core.errors import error_response

logger = logging.getLogger(__name__)

# 状态码 -> 机器可读错误码；没列到的落到 HTTP_ERROR
STATUS_CODE_TO_CODE = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    409: "CONFLICT",
    413: "PAYLOAD_TOO_LARGE",
    422: "VALIDATION_ERROR",
    429: "TOO_MANY_REQUESTS",
    500: "INTERNAL_ERROR",
}


def loc_to_str(loc):
    out = ""
    for p in loc:
        if p == "body":
            continue
        if isinstance(p, int):
            out += f"[{p}]"
        else:
            out += ("." if out else "") + str(p)
    return out


async def on_validation_error(request: Request, exc: RequestValidationError):
    errors = []
    for e in exc.errors():
        errors.append({
            "field": loc_to_str(e["loc"]),
            "type": e["type"],
            "reason": e["msg"],
        })
    return error_response(422, "VALIDATION_ERROR", "参数校验失败", errors)


async def on_http_exception(request: Request, exc: StarletteHTTPException):
    """接管所有 HTTPException(含框架抛的 404),detail 当 msg 用。"""
    code = STATUS_CODE_TO_CODE.get(exc.status_code, "HTTP_ERROR")
    return error_response(exc.status_code, code, str(exc.detail))


async def on_unhandled_exception(request: Request, exc: Exception):
    """兜底：任何没被接住的异常。细节只进日志，响应里不泄露。"""
    logger.exception("未捕获异常：%s %s", request.method, request.url.path)
    return error_response(500, "INTERNAL_ERROR", "服务器内部错误")