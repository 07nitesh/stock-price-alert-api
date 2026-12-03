import pytest

from app import create_app


class FakeDB:
    def __init__(self):
        self.quotes, self.watch, self.alerts = {}, {}, []

    def get_quote(self, s):
        return self.quotes.get(s)

    def save_quote(self, q):
        self.quotes[q["symbol"]] = dict(q)

    def list_watchlist(self):
        return list(self.watch.values())

    def get_watch(self, s):
        return self.watch.get(s)

    def add_watch(self, s, u, l):
        self.watch[s] = {"symbol": s, "upper_limit": u, "lower_limit": l}

    update_watch = add_watch

    def delete_watch(self, s):
        return self.watch.pop(s, None) is not None

    def add_alert(self, *args):
        self.alerts.append(args)


class FakeClient:
    calls = 0

    def get_quote(self, symbol):
        self.calls += 1
        return {"symbol": symbol, "price": 150.0, "change_percent": "1%",
                "volume": 10, "trading_day": "2024-10-01"}


@pytest.fixture
def ctx():
    db, av = FakeDB(), FakeClient()
    return create_app(db=db, client=av).test_client(), db, av


def test_second_quote_is_cached(ctx):
    http, _, av = ctx
    assert http.get("/api/quotes/ibm").json["source"] == "api"
    assert http.get("/api/quotes/IBM").json["source"] == "cache"
    assert av.calls == 1


def test_watchlist_crud(ctx):
    http, _, _ = ctx
    body = {"symbol": "IBM", "upper_limit": 200}
    assert http.post("/api/watchlist", json=body).status_code == 201
    assert http.post("/api/watchlist", json=body).status_code == 409
    assert http.put("/api/watchlist/IBM", json={"lower_limit": 90}).json["lower_limit"] == 90
    assert http.delete("/api/watchlist/IBM").status_code == 204
    assert http.get("/api/watchlist/IBM").status_code == 404


@pytest.mark.parametrize("body", [
    {"symbol": "IBM"},
    {"symbol": "IBM", "upper_limit": -1},
    {"symbol": "IBM", "upper_limit": 10, "lower_limit": 20},
    {"symbol": "bad symbol!", "upper_limit": 10},
])
def test_validation(ctx, body):
    response = ctx[0].post("/api/watchlist", json=body)
    assert response.status_code == 422
    assert response.json["error"]["code"] == "validation_error"


def test_threshold_triggers_alert(ctx):
    http, db, _ = ctx
    http.post("/api/watchlist", json={"symbol": "IBM", "upper_limit": 100})
    result = http.post("/api/watchlist/evaluate").json
    assert result["triggered"][0]["direction"] == "above"
    assert len(db.alerts) == 1
