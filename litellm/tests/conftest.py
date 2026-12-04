"""Pytest configuration for the litellm repository.

This module automatically loads environment variables from the user's
``~/.config/cloudmesh/.env`` file if it exists. The test suite, in
particular ``tests/test_uva_kimi.py``, expects the ``UVA_KIMI_KEY``
environment variable to be set. CI environments typically do not have
the ``.env`` file, so the loader gracefully ignores a missing file.

Only the Python standard library is used to keep the dependency footprint
minimal.
"""

from __future__ import annotations

import os
from pathlib import Path


def _load_cloudmesh_env() -> None:
    """Load environment variables from ``~/.config/cloudmesh/.env``.

    The file format follows the conventional ``KEY=VALUE`` pattern, one
    per line. Blank lines and lines beginning with ``#`` are ignored.
    Existing environment variables are not overwritten – this mirrors the
    behaviour of the popular ``python-dotenv`` package without requiring
    an external dependency.
    """
    env_path = Path(os.path.expanduser("~/.config/cloudmesh/.env"))
    if not env_path.is_file():
        # No .env file present; nothing to load.
        return

    try:
        with env_path.open("r", encoding="utf-8") as env_file:
            for line in env_file:
                # Strip whitespace and ignore comments / empty lines.
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                if "=" not in stripped:
                    # Skip malformed lines.
                    continue
                key, value = stripped.split("=", 1)
                # Remove optional surrounding quotes.
                if (value.startswith('"') and value.endswith('"')) or (
                    value.startswith("'") and value.endswith("'")
                ):
                    value = value[1:-1]
                # Set the variable only if it is not already defined.
                os.environ.setdefault(key, value)
    except Exception as exc:
        # In a testing context, we prefer to be tolerant: if loading fails,
        # simply ignore the error and let individual tests handle missing
        # variables.
        print(f"Warning: failed to load cloudmesh .env: {exc}")


# Load the environment variables as soon as this module is imported.
_load_cloudmesh_env()
