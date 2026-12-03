"""TTL cache: serve from MySQL while fresh, otherwise call the external API."""
from datetime import datetime, timezone


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _serialize(row, source):
    return {
        "symbol": row["symbol"],
        "price": float(row["price"]),
        "change_percent": row["change_percent"],
        "volume": row["volume"],
        "trading_day": str(row["trading_day"]),
        "fetched_at": row["fetched_at"].isoformat() + "Z",
        "source": source,
    }


def get_quote(db, client, symbol, ttl_seconds):
    cached = db.get_quote(symbol)
    if cached and (_utcnow() - cached["fetched_at"]).total_seconds() < ttl_seconds:
        return _serialize(cached, "cache")

    fresh = client.get_quote(symbol)
    fresh["fetched_at"] = _utcnow()
    db.save_quote(fresh)
    return _serialize(fresh, "api")
