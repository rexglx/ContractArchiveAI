from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path


def application_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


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
