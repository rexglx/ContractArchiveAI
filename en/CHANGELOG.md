# Changelog

This project follows [Semantic Versioning](https://semver.org/).

## [0.2.0] - 2026-07-30

### Added

- New `scripts/diagnose_paths.py` offline deployment diagnostic;
- New `start_windows.bat` and `start_unix.sh` launcher scripts (with dependency checks);
- `contract-archive-ai` console entry point after `pip install .`;
- Cross-platform directory fallback and portable deployment unit tests.

### Fixed

- Create runtime directories excluded by `.gitignore` on first launch;
- Remove the implicit dependency on a developer-machine working directory;
- Fall back to a cross-platform per-user data directory when the install
  location is read-only;
- Add `CONTRACT_ARCHIVE_HOME` environment variable for custom data directory;
- Show a user-friendly error dialog when GUI startup fails.

## [0.1.0] - 2026-07-30

### Added

- Learn a reviewable organization classification profile from representative PDFs;
- Daily classification using GLM-OCR and configurable DeepSeek models;
- Profile-driven filename generation and category-directory output;
- SHA-256 content deduplication, checkpoint resume, and JSONL audit trail;
- Basic masking of national ID numbers, bank card numbers, phone numbers, and email addresses;
- Tkinter GUI, offline core tests, and pre-publish security scan.
