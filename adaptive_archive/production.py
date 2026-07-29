from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
from pathlib import Path
from typing import Callable

from .clients import ModelClients
from .config import Settings
from .privacy import redact_sensitive_text
from .profile import compile_production_prompt


INVALID_FILENAME = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_name(value: object, limit: int = 80) -> str:
    text = INVALID_FILENAME.sub("_", str(value or "")).strip(" ._")
    text = re.sub(r"\s+", " ", text)
    return text[:limit] or "未知"


def unique_path(folder: Path, stem: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    candidate = folder / f"{stem}.pdf"
    counter = 1
    while candidate.exists():
        candidate = folder / f"{stem} ({counter}).pdf"
        counter += 1
    return candidate


def load_records(output_dir: Path) -> list[dict]:
    path = output_dir / "records.jsonl"
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return rows


def append_record(output_dir: Path, record: dict) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "records.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def processed_keys(output_dir: Path) -> set[str]:
    return {
        f"{row.get('source_filename')}|{row.get('file_sha256')}"
        for row in load_records(output_dir)
        if row.get("status") in {"SUCCESS", "DUPLICATE", "FAILED"}
        and row.get("source_filename")
        and row.get("file_sha256")
    }


def build_filename(result: dict, profile: dict) -> str:
    values = {
        "category_code": safe_name(result.get("category_code")),
        "category_label": safe_name(result.get("category_label")),
        "document_number": safe_name(result.get("document_number") or "无编号"),
        "title": safe_name(result.get("title")),
        "primary_entity": safe_name(result.get("primary_entity")),
        "secondary_entity": safe_name(result.get("secondary_entity")),
        "subject": safe_name(result.get("subject")),
        "document_date": safe_name(result.get("document_date")),
    }
    template = profile.get(
        "naming_template",
        "{category_label}_{document_number}_{primary_entity}",
    )
    try:
        rendered = template.format_map(values)
    except (KeyError, ValueError):
        rendered = "{category_label}_{document_number}_{primary_entity}".format_map(values)
    return safe_name(rendered, 180)


def run_production(
    input_dir: Path,
    output_dir: Path,
    profile: dict,
    clients: ModelClients,
    settings: Settings,
    logger: Callable[[str], None] | None = None,
    should_stop: Callable[[], bool] | None = None,
) -> dict[str, int]:
    log = logger or (lambda _message: None)
    stop = should_stop or (lambda: False)
    files = sorted(input_dir.glob("*.pdf"))
    history = load_records(output_dir)
    known_sources = processed_keys(output_dir)
    known_hashes = {
        row.get("file_sha256"): row
        for row in history
        if row.get("status") == "SUCCESS" and row.get("file_sha256")
    }
    counts = {"total": len(files), "success": 0, "duplicate": 0, "failed": 0, "skipped": 0}
    system_prompt = compile_production_prompt(profile)

    for index, path in enumerate(files, 1):
        if stop():
            break
        digest = sha256(path)
        source_key = f"{path.name}|{digest}"
        if source_key in known_sources:
            counts["skipped"] += 1
            log(f"[{index}/{len(files)}] 已处理，跳过：{path.name}")
            continue
        log(f"[{index}/{len(files)}] 正在处理：{path.name}")
        try:
            if digest in known_hashes:
                original = known_hashes[digest]
                destination = unique_path(output_dir / "重复文件", f"重复_{path.stem}")
                shutil.copy2(path, destination)
                record = {
                    "status": "DUPLICATE",
                    "source_filename": path.name,
                    "file_sha256": digest,
                    "output_relative_path": destination.relative_to(output_dir).as_posix(),
                    "duplicate_of": original.get("output_relative_path", ""),
                }
                append_record(output_dir, record)
                known_sources.add(source_key)
                counts["duplicate"] += 1
                continue

            ocr_text = clients.ocr_pdf(path)
            result = clients.json_completion(
                settings.fast_model,
                system_prompt,
                "请分析以下 OCR 文本并输出 JSON：\n" +
                redact_sensitive_text(ocr_text)[:settings.production_text_limit],
            )
            category = safe_name(result.get("category_label") or "其他")
            destination = unique_path(output_dir / category, build_filename(result, profile))
            if settings.copy_source:
                shutil.copy2(path, destination)
            else:
                shutil.move(path, destination)
            record = {
                **result,
                "status": "SUCCESS",
                "source_filename": path.name,
                "file_sha256": digest,
                "output_relative_path": destination.relative_to(output_dir).as_posix(),
                "profile_version": profile.get("profile_version"),
                "production_model": settings.fast_model,
            }
            append_record(output_dir, record)
            known_sources.add(source_key)
            known_hashes[digest] = record
            counts["success"] += 1
            log(f"成功 → {record['output_relative_path']}")
        except Exception as exc:
            failed = unique_path(output_dir / "处理失败文件", path.stem)
            archive_error = ""
            try:
                if settings.copy_source:
                    shutil.copy2(path, failed)
                else:
                    shutil.move(path, failed)
            except Exception as failed_exc:
                archive_error = str(failed_exc)
            record = {
                "status": "FAILED",
                "source_filename": path.name,
                "file_sha256": digest,
                "output_relative_path": (
                    failed.relative_to(output_dir).as_posix()
                    if failed.exists() else ""
                ),
                "error": str(exc),
                "archive_error": archive_error,
            }
            append_record(output_dir, record)
            known_sources.add(source_key)
            counts["failed"] += 1
            log(f"失败并已归入复盘目录 → {path.name}：{exc}")
    return counts
