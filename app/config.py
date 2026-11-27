import os

DATABASE_URL = os.getenv("HEALTH_INDEX_DATABASE_URL", "sqlite:///./health_index.db")
