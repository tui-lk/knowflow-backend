import os
import subprocess
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]


def _import_config(extra_env):
    env = os.environ.copy()
    env.update(extra_env)
    return subprocess.run(
        [sys.executable, "-c", "import core.config"],
        cwd=PROJECT_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_missing_or_short_secrets_are_rejected_at_import():
    missing = _import_config({"JWT_SECRET": ""})
    assert missing.returncode != 0
    assert "JWT_SECRET" in missing.stderr

    short = _import_config({"JWT_SECRET": "x" * 31})
    assert short.returncode != 0
    assert "JWT_SECRET" in short.stderr

    missing_db_password = _import_config({"DB_PASSWORD": ""})
    assert missing_db_password.returncode != 0
    assert "DB_PASSWORD" in missing_db_password.stderr

    valid = _import_config({"JWT_SECRET": "x" * 32})
    assert valid.returncode == 0, valid.stderr
