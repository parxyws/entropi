import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from entropi.app.core.config import configuration

logging_config = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {},
    "formatters": {
        "default": {
            "format": "[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d]: %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": configuration.LOG_LEVEL,
            "formatter": "default",
            "stream": sys.stdout,
        },
        "app_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": configuration.LOG_LEVEL,
            "formatter": "default",
            "filename": str(configuration.LOG_DIR / "app.log"),
            "maxBytes": 10 * 1024 * 1024,
            "backupCount": 5,
            "encoding": "utf-8",
        },
        "error_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": logging.ERROR,
            "formatter": "default",
            "filename": str(configuration.LOG_DIR / "error.log"),
            "maxBytes": 10 * 1024 * 1024,
            "backupCount": 5,
            "encoding": "utf-8",
        },
        "api_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": configuration.LOG_LEVEL,
            "formatter": "default",
            "filename": str(configuration.LOG_DIR / "api.log"),
            "maxBytes": 10 * 1024 * 1024,
            "backupCount": 5,
            "encoding": "utf-8",
        },
        "ml_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": configuration.LOG_LEVEL,
            "formatter": "default",
            "filename": str(configuration.LOG_DIR / "ml.log"),
            "maxBytes": 10 * 1024 * 1024,
            "backupCount": 5,
            "encoding": "utf-8",
        },
        "ui_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": configuration.LOG_LEVEL,
            "formatter": "default",
            "filename": str(configuration.LOG_DIR / "ui.log"),
            "maxBytes": 10 * 1024 * 1024,
            "backupCount": 5,
            "encoding": "utf-8",
        },
    },
    "loggers": {
        "app": {
            "level": configuration.LOG_LEVEL,
            "handlers": ["console", "app_file", "error_file"],
            "propagate": False,
        },
        "app.api": {
            "level": configuration.LOG_LEVEL,
            "handlers": ["console", "api_file", "error_file"],
            "propagate": False,
        },
        "app.models": {
            "level": configuration.LOG_LEVEL,
            "handlers": ["console", "ml_file", "error_file"],
            "propagate": False,
        },
        "app.ui": {
            "level": configuration.LOG_LEVEL,
            "handlers": ["console", "ui_file", "error_file"],
            "propagate": False,
        },
    },
}


def setup_logging(
    log_dir: Optional[Path] = None,
    log_level: Optional[str] = None,
    force_reconfigure: bool = False,
) -> logging.Logger:
    """Initialize structured application logging with rotating file handlers and console output."""
    target_dir = log_dir or configuration.LOG_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    level_str = (log_level or configuration.LOG_LEVEL).upper()
    level = getattr(logging, level_str, logging.INFO)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    if root_logger.handlers and not force_reconfigure and log_dir is None:
        return logging.getLogger("app")

    if root_logger.handlers:
        for h in list(root_logger.handlers):
            h.close()
        root_logger.handlers.clear()



    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 1. Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # 2. Main Application Log File (Rotating)
    app_log_path = target_dir / "app.log"
    app_file_handler = RotatingFileHandler(
        filename=app_log_path,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )
    app_file_handler.setLevel(level)
    app_file_handler.setFormatter(formatter)
    root_logger.addHandler(app_file_handler)

    # 3. Error Log File (Rotating)
    error_log_path = target_dir / "error.log"
    error_file_handler = RotatingFileHandler(
        filename=error_log_path,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )
    error_file_handler.setLevel(logging.ERROR)
    error_file_handler.setFormatter(formatter)
    root_logger.addHandler(error_file_handler)

    # 4. API Service Log File (Rotating)
    api_log_path = target_dir / "api.log"
    api_file_handler = RotatingFileHandler(
        filename=api_log_path,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    api_file_handler.setLevel(level)
    api_file_handler.setFormatter(formatter)

    # 5. ML Service Log File (Rotating)
    ml_log_path = target_dir / "ml.log"
    ml_file_handler = RotatingFileHandler(
        filename=ml_log_path,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    ml_file_handler.setLevel(level)
    ml_file_handler.setFormatter(formatter)

    # 6. UI Service Log File (Rotating)
    ui_log_path = target_dir / "ui.log"
    ui_file_handler = RotatingFileHandler(
        filename=ui_log_path,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    ui_file_handler.setLevel(level)
    ui_file_handler.setFormatter(formatter)

    # Configure the three major service loggers
    for name, handler in (
        ("app.api", api_file_handler),
        ("app.models", ml_file_handler),
        ("app.ui", ui_file_handler),
    ):
        svc_logger = logging.getLogger(name)
        svc_logger.setLevel(level)
        svc_logger.addHandler(console_handler)
        svc_logger.addHandler(handler)
        svc_logger.addHandler(error_file_handler)
        svc_logger.propagate = False

    app_logger = logging.getLogger("app")
    app_logger.info(f"Logging initialized. Level: {level_str}, Log Directory: {target_dir}")
    return app_logger


def get_logger(name: str) -> logging.Logger:
    """Get a named logger instance."""
    return logging.getLogger(name)


# Automatically initialize logging on module import
logger = setup_logging()
