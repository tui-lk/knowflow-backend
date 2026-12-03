from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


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
    return JSONResponse(
        status_code=422,
        content={"ok": False, "msg": "参数校验失败", "errors": errors},
    )
