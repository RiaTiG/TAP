import os
from pathlib import Path

from equipment_register.settings import *

HTTP_LOG_DIR = Path(os.environ["HTTP_LOG_DIR"])
HTTP_LOG_FILE = Path(os.environ["HTTP_LOG_FILE"])
HTTP_LOG_DIR.mkdir(parents=True, exist_ok=True)
TEMPLATES[0]["DIRS"] = [BASE_DIR / "templates"]

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {"client_ip": {"()": "lab5_logging.ClientIPFilter"}},
    "formatters": {
        "access": {
            "format": "{asctime} client_ip={client_ip} {message}",
            "style": "{",
            "datefmt": "%Y-%m-%dT%H:%M:%S%z",
        }
    },
    "handlers": {
        "access_file": {
            "class": "logging.FileHandler",
            "filename": str(HTTP_LOG_FILE),
            "encoding": "utf-8",
            "formatter": "access",
            "filters": ["client_ip"],
        }
    },
    "loggers": {
        "django.server": {
            "handlers": ["access_file"],
            "level": "INFO",
            "propagate": False,
        }
    },
}
