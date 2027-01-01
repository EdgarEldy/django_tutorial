"""Minimal environment helpers, so the project needs no extra dependency.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import os
from pathlib import Path


def load_env_file(path: Path) -> None:
    """Load KEY=VALUE lines from a .env file without overriding real variables."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def env(name: str, default: str = "") -> str:
    """Return an environment variable, or the default when it is not set."""
    return os.environ.get(name, default)


def env_list(name: str, default: str = "") -> list[str]:
    """Return a comma-separated environment variable as a list, without empty items."""
    return [item.strip() for item in env(name, default).split(",") if item.strip()]
