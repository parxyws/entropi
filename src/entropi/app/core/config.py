import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project root — 4 levels up from this file:
# config.py → core/ → app/ → entropi/ → src/ → project root
BASE_DIR = Path(__file__).resolve().parents[4]


class Configuration:
    DB_HOST: str = os.getenv("DATABASE_HOST", "localhost")
    DB_PROVIDER: str = os.getenv("DATABASE_PROVIDER", "sqlite")
    DB_USER: str = os.getenv("DATABASE_USER", "")
    DB_PASSWORD: str = os.getenv("DATABASE_PASSWORD", "")
    DB_PORT: str = os.getenv("DATABASE_PORT", "")
    DB_NAME: str = os.getenv("DATABASE_NAME", "db/entropy.db")

    @property
    def database_url(self) -> str:
        provider = self.DB_PROVIDER
        if provider == "sqlite":
            db_path = BASE_DIR / self.DB_NAME
            return f"sqlite:///{db_path}"

        driver_map = {
            "mysql": "pymysql",
            "mariadb": "pymysql",
            "postgresql": "psycopg2",
            "postgres": "psycopg2",
            "psql": "psycopg2",
        }
        driver = driver_map.get(provider)
        if driver:
            provider = f"{provider}+{driver}"
        return f"{provider}://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    API_KEY: str = os.getenv("API_KEY", "bbf97abcc7e152e0627fbb8b3b9634ef73ff77e35be1ca1df91b31b6316bc031")

    # Logging Configuration
    LOG_DIR: Path = BASE_DIR / os.getenv("LOG_DIR", "logs")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


configuration = Configuration()


