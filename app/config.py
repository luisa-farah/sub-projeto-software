from __future__ import annotations

import os


class Settings:
    app_name = os.getenv("APP_NAME", "avaliacoes-api")
    database_url = os.getenv("DATABASE_URL", "sqlite:///./avaliacoes.db")
    create_tables_on_startup = os.getenv("CREATE_TABLES_ON_STARTUP", "true").lower() == "true"


settings = Settings()
