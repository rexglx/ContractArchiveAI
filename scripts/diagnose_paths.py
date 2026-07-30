"""Offline deployment diagnostic for fresh clones and packaged builds."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from adaptive_archive.config import application_dir, ensure_work_directories


def main() -> None:
    findings: list[tuple[str, bool, str]] = []
    try:
        home = application_dir()
        findings.append(("writable application home", True, str(home)))
        for name, path in ensure_work_directories(home).items():
            findings.append((f"{name} directory", path.is_dir(), str(path)))
    except Exception as exc:
        findings.append(("writable application home", False, str(exc)))

    for module, package in (
        ("tkinter", "Python standard library"),
        ("fitz", "PyMuPDF"),
        ("openai", "openai"),
        ("zai", "zai-sdk"),
    ):
        findings.append(
            (
                f"dependency {package}",
                importlib.util.find_spec(module) is not None,
                module,
            )
        )

    for label, passed, detail in findings:
        print(f"[{'OK' if passed else 'FAIL'}] {label}: {detail}")
    failed = [label for label, passed, _detail in findings if not passed]
    if failed:
        raise SystemExit("Deployment diagnostic failed: " + ", ".join(failed))
    print("Deployment diagnostic passed.")


if __name__ == "__main__":
    main()
