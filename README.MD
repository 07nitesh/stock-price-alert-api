README.MD
# Stock Price Alert & Caching REST API

A modular Flask REST API that serves live equity quotes from Alpha Vantage, caches them in MySQL with a TTL, and logs price alerts for a watchlist.

## Features
- Live quote retrieval with request timeouts, retries with backoff and structured JSON errors
- MySQL-backed TTL cache that reduces external API calls
- Watchlist CRUD with payload validation
- Threshold evaluation that logs triggered alerts, queryable by symbol

## Tech Stack
Python, Flask, MySQL, SQL, Alpha Vantage API, JSON, Git

## Project Structure
```
├── app/
│   ├── __init__.py        # application factory
│   ├── config.py          # environment settings
│   ├── db.py              # MySQL queries
│   ├── errors.py          # JSON error handling
│   ├── validators.py      # input validation
│   ├── routes/            # quotes, watchlist, alerts
│   └── services/          # API client, cache, alert logic
├── sql/schema.sql
├── tests/test_api.py
├── .env.example
├── requirements.txt
├── requirements-dev.txt
└── run.py
```

## Setup
Requires Python 3.10+, MySQL 8 and a free [Alpha Vantage API key](https://www.alphavantage.co/support/#api-key).

```bash
git clone https://github.com/07nitesh/stock-price-alert-api.git
cd stock-price-alert-api
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # Windows: copy .env.example .env
```
Add your API key and MySQL password to `.env`, then create the tables (in MySQL Workbench, or from a terminal):
```bash
mysql -u root -p -e "source sql/schema.sql"
python run.py
```
The API runs at `http://127.0.0.1:5000`.

## API Endpoints
| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/quotes/<symbol>` | Get a quote (`source` is `api` or `cache`) |
| GET | `/api/watchlist` | List watchlist |
| POST | `/api/watchlist` | Add a symbol |
| GET | `/api/watchlist/<symbol>` | Get one entry |
| PUT | `/api/watchlist/<symbol>` | Replace both thresholds |
| DELETE | `/api/watchlist/<symbol>` | Remove a symbol |
| POST | `/api/watchlist/evaluate` | Check thresholds and log alerts |
| GET | `/api/alerts?symbol=IBM` | Latest 100 alerts (filter optional) |

### Examples
```bash
curl http://127.0.0.1:5000/api/quotes/IBM

curl -X POST http://127.0.0.1:5000/api/watchlist \
  -H "Content-Type: application/json" \
  -d '{"symbol": "IBM", "upper_limit": 250, "lower_limit": 180}'

curl -X POST http://127.0.0.1:5000/api/watchlist/evaluate
```

Error format:
```json
{"error": {"code": "validation_error", "message": "Invalid or missing 'symbol'."}}
```

## Tests
Tests use in-memory fakes, so no MySQL or API key is needed.
```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Limitations and Future Work
- Evaluation is triggered manually; a scheduler could run it periodically
- Repeated evaluations log repeated alerts while a threshold stays breached
- No authentication or connection pooling yet
- The free Alpha Vantage tier has a low daily request limit
