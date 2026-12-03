import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "")
    MYSQL = {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DATABASE", "stock_alerts"),
    }
    CACHE_TTL = int(os.getenv("CACHE_TTL_SECONDS", "300"))
    TIMEOUT = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "5"))
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
