from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", ".venv", "__pycache__", "build", "dist"}
TEXT_SUFFIXES = {".py", ".md", ".txt", ".json", ".toml", ".yaml", ".yml", ".example"}
SECRET_PATTERNS = [
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\b[A-Fa-f0-9]{32}\.[A-Za-z0-9_-]{10,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(
        r"(?i)(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)"
        r"\s*[:=]\s*['\"][^'\"]{8,}['\"]"
    ),
]
FORBIDDEN_FILES = {".env", "records.jsonl"}
FORBIDDEN_SUFFIXES = {".pdf", ".pem", ".key", ".p12", ".pfx"}


def main() -> None:
    findings = []
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.name in FORBIDDEN_FILES:
            findings.append(f"禁止提交的文件：{path.relative_to(ROOT)}")
        if path.is_file() and path.suffix.lower() in FORBIDDEN_SUFFIXES:
            findings.append(f"禁止提交的文件类型：{path.relative_to(ROOT)}")
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                findings.append(f"疑似密钥：{path.relative_to(ROOT)}")
    if findings:
        raise SystemExit("\n".join(findings))
    print("预发布检查通过：未发现常见密钥、私钥、合同或禁止提交文件。")


if __name__ == "__main__":
    main()
