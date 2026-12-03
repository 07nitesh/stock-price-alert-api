from flask import Flask

from .config import Config
from .db import Database
from .errors import register_error_handlers
from .routes.alerts import alerts_bp
from .routes.quotes import quotes_bp
from .routes.watchlist import watchlist_bp
from .services.alpha_vantage import AlphaVantageClient


def create_app(config=Config, db=None, client=None):
    app = Flask(__name__)
    app.config.from_object(config)
    app.extensions["db"] = db or Database(config.MYSQL)
    app.extensions["av_client"] = client or AlphaVantageClient(
        config.API_KEY, config.TIMEOUT, config.MAX_RETRIES
    )

    for blueprint in (quotes_bp, watchlist_bp, alerts_bp):
        app.register_blueprint(blueprint, url_prefix="/api")

    register_error_handlers(app)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
