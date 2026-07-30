from __future__ import annotations

import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


APP_HOME_ENV = "CONTRACT_ARCHIVE_HOME"
WORK_DIRECTORY_NAMES = ("samples", "profiles", "input", "output")


def install_dir() -> Path:
    """Return the executable directory or the source checkout root."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def user_data_dir() -> Path:
    """Return a per-user writable fallback on Windows, macOS, or Linux."""
    if sys.platform == "win32":
        base = Path(
            os.getenv("LOCALAPPDATA")
            or os.getenv("APPDATA")
            or Path.home()
        )
        return base / "ContractArchiveAI"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "ContractArchiveAI"
    return Path(os.getenv("XDG_DATA_HOME", Path.home() / ".local" / "share")) / (
        "contract-archive-ai"
    )


def is_writable_directory(path: Path) -> bool:
    """Create and probe a directory without leaving a test file behind."""
    try:
        path.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(prefix=".write_test_", dir=path):
            pass
        return True
    except OSError:
        return False


def ensure_work_directories(base: Path) -> dict[str, Path]:
    """Create every ignored runtime directory required by a fresh clone."""
    directories = {name: base / name for name in WORK_DIRECTORY_NAMES}
    for path in directories.values():
        path.mkdir(parents=True, exist_ok=True)
    return directories


def is_source_checkout(path: Path) -> bool:
    """Distinguish a Git/source checkout from an installed site-packages path."""
    return (
        (path / "pyproject.toml").is_file()
        and (path / "app.py").is_file()
        and (path / "adaptive_archive").is_dir()
    )


def application_dir() -> Path:
    """Resolve a writable runtime home without using developer-machine paths.

    Resolution order:
    1. ``CONTRACT_ARCHIVE_HOME`` when explicitly configured;
    2. the source checkout / executable directory when writable;
    3. the operating system's per-user application-data directory.
    """
    override = os.getenv(APP_HOME_ENV, "").strip()
    if override:
        selected = Path(override).expanduser().resolve()
        if not is_writable_directory(selected):
            raise RuntimeError(
                f"{APP_HOME_ENV} 指向的目录不可写：{selected}"
            )
        ensure_work_directories(selected)
        return selected

    preferred = install_dir()
    may_use_install_dir = bool(getattr(sys, "frozen", False)) or is_source_checkout(
        preferred
    )
    selected = (
        preferred
        if may_use_install_dir and is_writable_directory(preferred)
        else user_data_dir()
    )
    if not is_writable_directory(selected):
        raise RuntimeError(f"无法创建可写的程序数据目录：{selected}")
    ensure_work_directories(selected)
    return selected


@dataclass
class Settings:
    zhipu_api_key: str = ""
    deepseek_api_key: str = ""
    profile_model: str = os.getenv("DEEPSEEK_PROFILE_MODEL", "deepseek-v4-pro")
    fast_model: str = os.getenv("DEEPSEEK_FAST_MODEL", "deepseek-v4-flash")
    ocr_model: str = os.getenv("ZHIPU_OCR_MODEL", "glm-ocr")
    deepseek_base_url: str = "https://api.deepseek.com"
    request_timeout: float = 180.0
    retry_attempts: int = 3
    retry_base_delay: float = 5.0
    sample_batch_size: int = 8
    sample_text_limit: int = 3500
    production_text_limit: int = 7000
    copy_source: bool = True

    @classmethod
    def from_environment(cls) -> "Settings":
        return cls(
            zhipu_api_key=os.getenv("ZHIPU_API_KEY", "").strip(),
            deepseek_api_key=os.getenv("DEEPSEEK_API_KEY", "").strip(),
        )
