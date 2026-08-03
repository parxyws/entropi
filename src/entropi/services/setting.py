from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from entropi.databases.models import MLConfig

DEFAULT_SETTINGS: dict[str, float] = {
    "confidence_threshold": 0.20,
    "gap_threshold": 0.03,
    "eff_threshold": 0.38,
}


@dataclass
class SettingItem:
    key: str
    value: float
    description: Optional[str] = None
    updated_at: Optional[datetime] = None


def get_all_settings(session: Session) -> list[MLConfig]:
    """Retrieve all configuration entries from the database."""
    return list(session.scalars(select(MLConfig)).all())


def get_settings_dict(session: Session) -> dict[str, float]:
    """Retrieve all configuration settings as a key-value dictionary.
    Falls back to DEFAULT_SETTINGS for any missing standard keys.
    """
    db_configs = session.scalars(select(MLConfig)).all()
    result = dict(DEFAULT_SETTINGS)
    for cfg in db_configs:
        result[cfg.key] = cfg.value
    return result


def get_setting(session: Session, key: str, default: float | None = None) -> float | None:
    """Retrieve a single setting value by key."""
    config = session.scalar(select(MLConfig).where(MLConfig.key == key))
    if config is not None:
        return config.value
    if default is not None:
        return default
    return DEFAULT_SETTINGS.get(key)


def upsert_setting(
    session: Session,
    key: str,
    value: float,
    description: str | None = None,
) -> MLConfig:
    """Create or update a single configuration setting."""
    config = session.scalar(select(MLConfig).where(MLConfig.key == key))
    if config is None:
        config = MLConfig(key=key, value=float(value), description=description)
        session.add(config)
    else:
        config.value = float(value)
        if description is not None:
            config.description = description
        config.updated_at = datetime.now()

    session.commit()
    session.refresh(config)
    return config


def update_settings_batch(session: Session, settings_map: dict[str, float]) -> dict[str, float]:
    """Update multiple configuration settings simultaneously."""
    updated: dict[str, float] = {}
    for key, value in settings_map.items():
        cfg = session.scalar(select(MLConfig).where(MLConfig.key == key))
        if cfg is None:
            cfg = MLConfig(key=key, value=float(value))
            session.add(cfg)
        else:
            cfg.value = float(value)
            cfg.updated_at = datetime.now()
        updated[key] = float(value)

    session.commit()
    return updated

def set_active_batch() -> str:
    """Set the active batch."""
