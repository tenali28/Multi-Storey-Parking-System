
import os
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_auth_import(app_env, jwt_secret=None):
    environment = os.environ.copy()

    environment["APP_ENV"] = app_env
    environment.pop("JWT_SECRET", None)

    if jwt_secret is not None:
        environment["JWT_SECRET"] = jwt_secret

    return subprocess.run(
        [
            sys.executable,
            "-c",
            "import backend.auth",
        ],
        cwd=PROJECT_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )


def test_development_allows_missing_jwt_secret():
    result = run_auth_import("development")

    assert result.returncode == 0


def test_production_rejects_missing_jwt_secret():
    result = run_auth_import("production")

    assert result.returncode != 0
    assert "JWT_SECRET must be configured in production." in result.stderr


@pytest.mark.parametrize(
    "weak_secret",
    [
        "short",
        "development-secret-change-before-production",
        "your-secret-key",
        "replace_with_a_real_secret",
        "changeme123",
    ],
)
def test_production_rejects_weak_or_placeholder_secrets(weak_secret):
    result = run_auth_import("production", weak_secret)

    assert result.returncode != 0


def test_production_accepts_strong_jwt_secret():
    strong_secret = "a" * 48

    result = run_auth_import("production", strong_secret)

    assert result.returncode == 0, result.stderr


def test_invalid_app_environment_is_rejected():
    result = run_auth_import("prod")

    assert result.returncode != 0
    assert "APP_ENV must be either" in result.stderr
