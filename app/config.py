import os
from pathlib import Path


class Config:
    SECRET_KEY = os.environ.get("SUPPORTDESK_SECRET_KEY", "local-interview-only")
    DATABASE = os.environ.get("SUPPORTDESK_DATABASE")
    JSON_SORT_KEYS = False
