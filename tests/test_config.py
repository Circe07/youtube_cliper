from app.core.config import Settings


def test_settings_reads_database_url_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://app:secret@db:5432/clipper_ai")

    settings = Settings()

    assert settings.database_url == "postgresql+psycopg://app:secret@db:5432/clipper_ai"
