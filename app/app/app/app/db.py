"""All SQL lives here. Queries are parameterised to prevent SQL injection."""
from contextlib import contextmanager

import mysql.connector


class Database:
    def __init__(self, settings):
        self.settings = settings

    @contextmanager
    def cursor(self):
        conn = mysql.connector.connect(**self.settings)
        cur = conn.cursor(dictionary=True)
        try:
            yield cur
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()

    def _all(self, sql, params=()):
        with self.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _write(self, sql, params=()):
        with self.cursor() as cur:
            cur.execute(sql, params)
            return cur.rowcount

    # Quote cache
    def get_quote(self, symbol):
        rows = self._all("SELECT * FROM quotes WHERE symbol = %s", (symbol,))
        return rows[0] if rows else None

    def save_quote(self, q):
        self._write(
            """REPLACE INTO quotes
               (symbol, price, change_percent, volume, trading_day, fetched_at)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (q["symbol"], q["price"], q["change_percent"], q["volume"],
             q["trading_day"], q["fetched_at"]),
        )

    # Watchlist
    def list_watchlist(self):
        return self._all("SELECT * FROM watchlist ORDER BY symbol")

    def get_watch(self, symbol):
        rows = self._all("SELECT * FROM watchlist WHERE symbol = %s", (symbol,))
        return rows[0] if rows else None

    def add_watch(self, symbol, upper, lower):
        self._write(
            "INSERT INTO watchlist (symbol, upper_limit, lower_limit) VALUES (%s, %s, %s)",
            (symbol, upper, lower),
        )

    def update_watch(self, symbol, upper, lower):
        self._write(
            "UPDATE watchlist SET upper_limit = %s, lower_limit = %s WHERE symbol = %s",
            (upper, lower, symbol),
        )

    def delete_watch(self, symbol):
        return self._write("DELETE FROM watchlist WHERE symbol = %s", (symbol,)) > 0

    # Alerts
    def add_alert(self, symbol, direction, threshold, price):
        self._write(
            "INSERT INTO alerts (symbol, direction, threshold, price) VALUES (%s, %s, %s, %s)",
            (symbol, direction, threshold, price),
        )

    def list_alerts(self, symbol=None, limit=100):
        if symbol:
            return self._all(
                "SELECT * FROM alerts WHERE symbol = %s ORDER BY id DESC LIMIT %s",
                (symbol, limit),
            )
        return self._all("SELECT * FROM alerts ORDER BY id DESC LIMIT %s", (limit,))
