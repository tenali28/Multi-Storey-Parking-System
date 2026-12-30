
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from jose import JWTError, jwt


load_dotenv()


APP_ENV = os.getenv("APP_ENV", "development").strip().lower()

if APP_ENV not in {"development", "production"}:
    raise RuntimeError(
        "APP_ENV must be either 'development' or 'production'."
    )


ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

DEVELOPMENT_SECRET = "development-secret-change-before-production"

PLACEHOLDER_SECRETS = {
    DEVELOPMENT_SECRET,
    "your-secret-key",
    "your-jwt-secret",
    "change-me",
    "changeme",
    "secret",
    "test",
}


def get_jwt_secret() -> str:
    configured_secret = os.getenv("JWT_SECRET")

    if configured_secret is not None:
        configured_secret = configured_secret.strip()

    if APP_ENV == "production":
        if not configured_secret:
            raise RuntimeError(
                "JWT_SECRET must be configured in production."
            )

        if len(configured_secret.encode("utf-8")) < 32:
            raise RuntimeError(
                "Production JWT_SECRET must contain at least 32 bytes."
            )

        normalized_secret = configured_secret.lower()

        if (
            normalized_secret in PLACEHOLDER_SECRETS
            or normalized_secret.startswith(
                ("replace_", "your_", "changeme", "change-me")
            )
        ):
            raise RuntimeError(
                "Production JWT_SECRET cannot be a placeholder value."
            )

        return configured_secret

    # Preserve convenient local development.
    return configured_secret or DEVELOPMENT_SECRET


SECRET_KEY = get_jwt_secret()


def hash_password(
    password: str,
    salt: str | None = None
) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000
    )

    return salt, password_hash.hex()


def verify_password(
    password: str,
    salt: str,
    stored_hash: str
) -> bool:
    _, password_hash = hash_password(password, salt)

    return hmac.compare_digest(
        password_hash,
        stored_hash
    )


def create_access_token(username: str) -> str:
    expire = (
        datetime.now(timezone.utc)
        + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    payload = {
        "sub": username,
        "exp": expire
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def decode_access_token(token: str) -> str | None:
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if not username:
            return None

        return username

    except JWTError:
        return None
