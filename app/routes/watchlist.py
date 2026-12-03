from flask import Blueprint, current_app, request

from ..errors import APIError
from ..services import alert_service, quote_service
from ..validators import clean_limits, clean_symbol, json_body

watchlist_bp = Blueprint("watchlist", __name__)


def _db():
    return current_app.extensions["db"]


def _serialize(row):
    return {
        "symbol": row["symbol"],
        "upper_limit": None if row["upper_limit"] is None else float(row["upper_limit"]),
        "lower_limit": None if row["lower_limit"] is None else float(row["lower_limit"]),
    }


def _find(symbol):
    row = _db().get_watch(clean_symbol(symbol))
    if not row:
        raise APIError("Symbol is not on the watchlist.", 404, "not_found")
    return row


@watchlist_bp.get("/watchlist")
def list_items():
    return {"watchlist": [_serialize(r) for r in _db().list_watchlist()]}


@watchlist_bp.post("/watchlist")
def create_item():
    payload = json_body(request)
    symbol = clean_symbol(payload.get("symbol"))
    upper, lower = clean_limits(payload)
    if _db().get_watch(symbol):
        raise APIError("Symbol is already on the watchlist.", 409, "conflict")
    _db().add_watch(symbol, upper, lower)
    return _serialize(_db().get_watch(symbol)), 201


@watchlist_bp.get("/watchlist/<symbol>")
def get_item(symbol):
    return _serialize(_find(symbol))


@watchlist_bp.put("/watchlist/<symbol>")
def update_item(symbol):
    row = _find(symbol)
    upper, lower = clean_limits(json_body(request))
    _db().update_watch(row["symbol"], upper, lower)
    return _serialize(_db().get_watch(row["symbol"]))


@watchlist_bp.delete("/watchlist/<symbol>")
def delete_item(symbol):
    _db().delete_watch(_find(symbol)["symbol"])
    return "", 204


@watchlist_bp.post("/watchlist/evaluate")
def evaluate():
    triggered, errors = [], []
    for watch in _db().list_watchlist():
        try:
            quote = quote_service.get_quote(
                _db(), current_app.extensions["av_client"],
                watch["symbol"], current_app.config["CACHE_TTL"],
            )
        except APIError as err:
            errors.append({"symbol": watch["symbol"], "code": err.code})
            continue
        triggered += alert_service.evaluate(_db(), watch, quote["price"])
    return {"triggered": triggered, "errors": errors}
