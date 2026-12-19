"""The answering-model settings saved by the web Settings page.

The web app stores them under `<repo>/data/workbench`. The paper question-answering route applies them on top of
the values from config.toml and the environment, so that the model chosen in the interface is the one that answers.
"""
from __future__ import annotations

import dataclasses
import json
import os
from pathlib import Path
from typing import Any

from ..config import Settings


def _read(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


def apply_workbench_settings(settings: Settings) -> Settings:
    root = Path(os.getenv("CHEMSEARCH_WORKBENCH_DATA_DIR") or Path(settings.root_dir) / "data" / "workbench")
    saved = _read(root / "settings.json")
    secrets = _read(root / "secrets.local.json")
    changes: dict[str, Any] = {}
    if str(saved.get("qa_base_url") or "").strip():
        changes["openai_base_url"] = str(saved["qa_base_url"]).strip().rstrip("/")
    if str(saved.get("qa_model") or "").strip():
        changes["openai_model"] = str(saved["qa_model"]).strip()
    # a local server needs no key, and the Settings page lets it stay empty
    changes["openai_api_key"] = (
        str(secrets.get("qa_api_key") or "").strip()
        or settings.openai_api_key
        or os.getenv("DEEPSEEK_API_KEY")
        or "local"
    )
    timeout = saved.get("qa_timeout_seconds")
    if isinstance(timeout, (int, float)) and timeout > 0:
        changes["request_timeout"] = float(timeout)
    return dataclasses.replace(settings, **changes)
