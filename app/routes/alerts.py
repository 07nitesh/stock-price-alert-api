from flask import Blueprint, current_app, request

from ..validators import clean_symbol

alerts_bp = Blueprint("alerts", __name__)


@alerts_bp.get("/alerts")
def list_alerts():
    symbol = request.args.get("symbol")
    rows = current_app.extensions["db"].list_alerts(
        clean_symbol(symbol) if symbol else None
    )
    return {"alerts": [
        {
            "id": r["id"],
            "symbol": r["symbol"],
            "direction": r["direction"],
            "threshold": float(r["threshold"]),
            "price": float(r["price"]),
            "triggered_at": r["triggered_at"].isoformat(),
        }
        for r in rows
    ]}
