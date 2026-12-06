"""Runtime settings from the environment or `.env` (never committed).

Only secrets and machine-specific paths live here. Everything that affects results lives
in versioned YAML under config/.
"""

from __future__ import annotations

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

MIN_SALT_CHARS = 8


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SIP_", env_file=".env", extra="ignore")

    # HMAC key for author hashing (SPEC §2). Never rotate during a study: rotation breaks joins.
    author_salt: SecretStr | None = None


class MissingSalt(RuntimeError):
    pass


def author_salt_bytes(settings: Settings | None = None) -> bytes:
    """The salt as bytes, or a clear error. Ingest must not run without it."""
    s = settings or Settings()
    if s.author_salt is None or len(s.author_salt.get_secret_value()) < MIN_SALT_CHARS:
        raise MissingSalt(
            f"SIP_AUTHOR_SALT is missing or shorter than {MIN_SALT_CHARS} characters. "
            "Set it in .env (gitignored); e.g. generate one with `openssl rand -hex 32`."
        )
    return s.author_salt.get_secret_value().encode("utf-8")
