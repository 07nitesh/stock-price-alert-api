import math
import re

from .errors import APIError

SYMBOL_RE = re.compile(r"^[A-Z0-9.\-]{1,15}$")


def clean_symbol(value):
    symbol = value.strip().upper() if isinstance(value, str) else ""
    if not SYMBOL_RE.match(symbol):
        raise APIError("Invalid or missing 'symbol'.", 422, "validation_error")
    return symbol


def clean_limits(payload):
    limits = []
    for field in ("upper_limit", "lower_limit"):
        value = payload.get(field)
        if value is not None:
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not math.isfinite(value) or not 0 < value < 1e10):
                raise APIError(f"'{field}' must be a positive number.", 422, "validation_error")
        limits.append(value)

    upper, lower = limits
    if upper is None and lower is None:
        raise APIError("Provide 'upper_limit' and/or 'lower_limit'.", 422, "validation_error")
    if upper is not None and lower is not None and lower >= upper:
        raise APIError("'lower_limit' must be less than 'upper_limit'.", 422, "validation_error")
    return upper, lower


def json_body(request):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise APIError("Request body must be a JSON object.", 400, "invalid_json")
    return payload
