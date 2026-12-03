import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ..errors import APIError

BASE_URL = "https://www.alphavantage.co/query"


class AlphaVantageClient:
    def __init__(self, api_key, timeout=5, max_retries=3):
        self.api_key = api_key
        self.timeout = timeout
        self.session = requests.Session()
        retry = Retry(
            total=max_retries,
            backoff_factor=0.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET",),
        )
        self.session.mount("https://", HTTPAdapter(max_retries=retry))

    def get_quote(self, symbol):
        params = {"function": "GLOBAL_QUOTE", "symbol": symbol, "apikey": self.api_key}
        try:
            response = self.session.get(BASE_URL, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
        except requests.Timeout:
            raise APIError("Alpha Vantage request timed out.", 504, "upstream_timeout")
        except (requests.RequestException, ValueError):
            raise APIError("Could not reach Alpha Vantage.", 502, "upstream_error")

        # Alpha Vantage reports rate limits with HTTP 200 and a message field.
        if "Note" in data or "Information" in data:
            raise APIError("Alpha Vantage rate limit or key restriction.", 429, "rate_limited")

        quote = data.get("Global Quote")
        if not quote:
            raise APIError(f"No quote found for '{symbol}'.", 404, "symbol_not_found")

        try:
            return {
                "symbol": symbol,
                "price": float(quote["05. price"]),
                "change_percent": quote.get("10. change percent"),
                "volume": int(quote.get("06. volume", 0)),
                "trading_day": quote.get("07. latest trading day"),
            }
        except (KeyError, ValueError):
            raise APIError("Unexpected response from Alpha Vantage.", 502, "upstream_error")
