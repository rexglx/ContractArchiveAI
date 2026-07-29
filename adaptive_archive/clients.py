from __future__ import annotations

import base64
import json
import time
from pathlib import Path
from typing import Any, Callable

import fitz
from openai import OpenAI

try:
    from zai import ZhipuAiClient
except ImportError:
    from zhipuai import ZhipuAI as ZhipuAiClient

from .config import Settings


class ModelClients:
    def __init__(self, settings: Settings, logger: Callable[[str], None] | None = None):
        if not settings.zhipu_api_key or not settings.deepseek_api_key:
            raise ValueError("智谱和 DeepSeek API Key 均不能为空")
        self.settings = settings
        self.log = logger or (lambda _message: None)
        self.zhipu = ZhipuAiClient(
            api_key=settings.zhipu_api_key,
            timeout=settings.request_timeout,
            max_retries=0,
        )
        self.deepseek = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
            timeout=settings.request_timeout,
            max_retries=0,
        )

    def _retry(self, operation: Callable[[], Any], label: str) -> Any:
        for attempt in range(1, self.settings.retry_attempts + 1):
            try:
                return operation()
            except Exception as exc:
                message = str(exc).lower()
                retryable = any(word in message for word in (
                    "timeout", "timed out", "connection", "rate limit",
                    "too many requests", "server error", "gateway", "503", "502",
                ))
                if not retryable or attempt >= self.settings.retry_attempts:
                    raise
                delay = self.settings.retry_base_delay * (2 ** (attempt - 1))
                self.log(f"{label} 请求失败：{exc}；{delay:.0f} 秒后重试")
                time.sleep(delay)
        raise RuntimeError(f"{label} 未返回结果")

    @staticmethod
    def _ocr_text(response: Any) -> str:
        value = getattr(response, "md_results", None)
        if isinstance(value, str):
            return value
        if isinstance(value, list):
            return "\n".join(str(item) for item in value)
        return str(response)

    def ocr_pdf(self, path: Path) -> str:
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        payload = f"data:application/pdf;base64,{encoded}"
        try:
            response = self._retry(
                lambda: self.zhipu.layout_parsing.create(
                    model=self.settings.ocr_model, file=payload
                ),
                "PDF OCR",
            )
            text = self._ocr_text(response).strip()
            if text:
                return text
        except Exception as exc:
            self.log(f"PDF OCR 不稳定，改用关键页图片：{exc}")
        return self._ocr_key_pages(path)

    def _ocr_key_pages(self, path: Path) -> str:
        document = fitz.open(path)
        results: list[str] = []
        try:
            indexes = [0]
            if len(document) > 1:
                indexes.append(1)
            if len(document) > 2:
                indexes.append(len(document) - 1)
            for index in dict.fromkeys(indexes):
                pixmap = document[index].get_pixmap(
                    matrix=fitz.Matrix(2, 2), alpha=False
                )
                encoded = base64.b64encode(
                    pixmap.tobytes("jpeg", jpg_quality=82)
                ).decode("ascii")
                payload = f"data:image/jpeg;base64,{encoded}"
                response = self._retry(
                    lambda payload=payload: self.zhipu.layout_parsing.create(
                        model=self.settings.ocr_model, file=payload
                    ),
                    f"图片 OCR 第 {index + 1} 页",
                )
                results.append(f"[第 {index + 1} 页]\n{self._ocr_text(response)}")
        finally:
            document.close()
        text = "\n\n".join(results).strip()
        if not text:
            raise ValueError("OCR 未返回有效文本")
        return text

    def json_completion(self, model: str, system: str, user: str) -> dict[str, Any]:
        response = self._retry(
            lambda: self.deepseek.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                response_format={"type": "json_object"},
            ),
            model,
        )
        content = response.choices[0].message.content or "{}"
        return json.loads(content)
