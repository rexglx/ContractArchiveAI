# ContractArchiveAI

Adaptive document classification and archiving for organizations.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

> Current version: `v0.2.0`. The project is in early public beta — please validate results with fictional or sanitized documents first.

Rather than hard-coding one organization's classification rules, ContractArchiveAI
learns your classification taxonomy, fields, naming conventions, and entity roles
from 50–100 representative documents you provide. It produces a reviewable
`organization_profile.json`, then delegates daily bulk archiving to a fast,
low-cost model.

中文版: [../README.md](../README.md)

## How It Works

### Phase A: Organization Sample Learning

1. You prepare 50–100 representative PDFs;
2. GLM-OCR extracts text;
3. `deepseek-v4-pro` summarizes categories, fields, numbering, and naming patterns in batches;
4. A high-capability model merges batch reports;
5. The system generates an organization profile, classification taxonomy, and production prompts;
6. You review and optionally edit the JSON before going live.

Sample documents are never committed to this repository. Generated profiles are
excluded by `.gitignore` by default.

### Phase B: Daily Production

1. GLM-OCR extracts text from a single document;
2. `deepseek-v4-flash` classifies it and extracts fields based on the organization profile;
3. A rule engine generates filenames, organizes output into category directories, deduplicates content, and writes audit records;
4. Already-processed files are automatically skipped; failed files are collected into a review directory.

## Quick Start

```powershell
git clone https://github.com/rexglx/ContractArchiveAI.git
cd ContractArchiveAI
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/diagnose_paths.py
python app.py
```

Requires Python 3.10 or later. API keys can be entered temporarily in the GUI,
or set as `ZHIPU_API_KEY` and `DEEPSEEK_API_KEY` environment variables. This
project does **not** auto-load `.env` files; `.env.example` is provided for
documentation purposes only.

### Default Directories and Portable Deployments

On first launch, the application creates all ignored runtime directories, so a
fresh clone does not require manually-created empty folders:

```text
samples/    representative learning PDFs
profiles/   generated organization profiles
input/      PDFs waiting for daily processing
output/     archived files and audit records
```

The runtime home is selected in this order:

1. `CONTRACT_ARCHIVE_HOME`, when explicitly set;
2. the source checkout or executable directory, when writable;
3. the current user's application-data directory:
   - Windows: `%LOCALAPPDATA%\ContractArchiveAI`
   - macOS: `~/Library/Application Support/ContractArchiveAI`
   - Linux: `$XDG_DATA_HOME/contract-archive-ai` or
     `~/.local/share/contract-archive-ai`

After creating the virtual environment and installing dependencies, Windows
users may run `start_windows.bat`; Linux/macOS users may run
`sh start_unix.sh`. Both launchers run the offline path/dependency diagnostic
before starting the GUI.

The repository can also be installed as a local Python package:

```powershell
python -m pip install .
contract-archive-ai
```

Package-managed installation locations are commonly read-only, so this mode
automatically uses the per-user data directory described above.

After launching:

1. Under "Sample Learning", select representative PDFs and generate an organization profile;
2. Manually review and revise the generated profile JSON;
3. Under "Daily Archiving", select input/output directories and the profile file, then start processing.

The program copies source files by default — original PDFs are never modified.
Archiving output includes categorized directories, a failed-files directory, and
a `records.jsonl` audit trail.

## Privacy & Security

- Do not commit real contracts, OCR text, API keys, or organization profiles;
- National ID numbers, bank card numbers, phone numbers, and email addresses are masked before sample learning;
- Company names and business terms are preserved by default, as they are essential for entity-role and category learning;
- Confirm that sending documents to third-party models complies with your organization's data export, confidentiality, and vendor policies;
- This project is not legal advice or a records-compliance certification tool — critical records should always retain human review.

## Project Structure

```text
app.py                         GUI application
start_windows.bat              Windows diagnostic launcher
start_unix.sh                  Linux/macOS diagnostic launcher
adaptive_archive/
  config.py                    Model and runtime configuration
  clients.py                   OCR, model calls, and retry logic
  privacy.py                   Sensitive-field masking
  profile.py                   Organization profile and production prompts
  learning.py                  Sample learning
  production.py                Classification, naming, archiving, dedup, resume
profiles/example_profile.json  Public fictional example
tests/                         Offline unit tests
scripts/diagnose_paths.py      Path and dependency diagnostic
```

## Model Configuration

Defaults:

- Sample learning: `deepseek-v4-pro`
- Daily production: `deepseek-v4-flash`
- OCR: `glm-ocr`

All model identifiers can be changed via environment variables or the GUI,
so model upgrades never require code changes.

## Known Limitations

- Only top-level PDFs in the input directory are processed;
- OCR and classification rely on third-party cloud services and may incur costs;
- Desensitization is rule-based and cannot guarantee detection of all sensitive information;
- Automatic classification may produce errors — important contracts and records must be reviewed by a human;
- Local OCR, private model backends, and a CLI interface are not yet available.

## Development & Testing

Run:

```powershell
python scripts/prepublish_check.py
python scripts/diagnose_paths.py
python -m unittest discover -s tests -v
```

Architecture overview: [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md).
Contributing guide: [CONTRIBUTING.md](../CONTRIBUTING.md).
Security policy: [SECURITY.md](../SECURITY.md).

## License

This project is licensed under the [MIT License](../LICENSE). Third-party APIs,
SDKs, and model services are governed by their own terms.
