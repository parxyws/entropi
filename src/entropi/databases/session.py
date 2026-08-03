
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from entropi.app.core.config import configuration

_connect_args = {}
if configuration.DB_PROVIDER == "sqlite":
    _connect_args["check_same_thread"] = False

engine = create_engine(
    configuration.database_url,
    pool_pre_ping=True,
    pool_recycle=3600,
    connect_args=_connect_args,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Create all tables defined in the ORM metadata."""
    from entropi.databases.models import Base
    Base.metadata.create_all(bind=engine)
