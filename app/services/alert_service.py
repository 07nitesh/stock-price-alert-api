
def evaluate(db, watch, price):
    """Log an alert for each threshold the price has reached."""
    triggered = []
    upper, lower = watch["upper_limit"], watch["lower_limit"]
    checks = (
        ("above", upper, upper is not None and price >= float(upper)),
        ("below", lower, lower is not None and price <= float(lower)),
    )
    for direction, threshold, hit in checks:
        if hit:
            db.add_alert(watch["symbol"], direction, float(threshold), price)
            triggered.append({
                "symbol": watch["symbol"],
                "direction": direction,
                "threshold": float(threshold),
                "price": price,
            })
    return triggered
