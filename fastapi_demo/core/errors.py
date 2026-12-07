"""统一错误响应：所有出错接口都返回 {"ok": false, "code": ..., "msg": ..., "errors": [...]}。"""

from fastapi.responses import JSONResponse


def error_response(status_code: int, code: str, msg: str, errors: list | None = None) -> JSONResponse:
    """造一个统一格式的错误响应。

    status_code: HTTP 状态码，如 422
    code:        机器读的错误码，如 "VALIDATION_ERROR"
    msg:         人读的说明，如 "参数校验失败"
    errors:      字段级明细列表；不传或传 [] 时输出空列表
    """
    return JSONResponse(
        status_code=status_code,
        content={
            "ok": False,
            "code": code,
            "msg": msg,
            "errors": errors or [],
        },
    )