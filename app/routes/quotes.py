from flask import Blueprint, current_app

from ..services import quote_service
from ..validators import clean_symbol

quotes_bp = Blueprint("quotes", __name__)


@quotes_bp.get("/quotes/<symbol>")
def quote(symbol):
    return quote_service.get_quote(
        current_app.extensions["db"],
        current_app.extensions["av_client"],
        clean_symbol(symbol),
        current_app.config["CACHE_TTL"],
    )
