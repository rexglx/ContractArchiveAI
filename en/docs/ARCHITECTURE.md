# Architecture

## Core Principles

1. Core code contains zero hard-coded company names, numbering schemes, or classification constants;
2. Organizational knowledge lives in replaceable profile files, not in Python source;
3. Sample learning and daily production use different models with different cost strategies;
4. Models handle understanding; deterministic Python rules handle naming, dedup, resume, and disk output;
5. All failures must be visible, traceable, and re-triable.

## Data Flow

```text
50–100 representative samples
        │
        ▼
GLM-OCR + sensitive-field masking
        │
        ▼
V4-Pro batch observation (default 8 docs per batch)
        │
        ▼
V4-Pro merges taxonomy, fields, and prompts
        │
        ▼
organization_profile.json ── human review / revision
        │
        ▼
Daily PDFs → GLM-OCR → V4-Flash → Rule engine
        │
        ├─ Category directories
        ├─ Canonical filenames
        ├─ Duplicate files
        ├─ Failed files
        └─ records.jsonl
```

## Why Not Train a Model

The current version is "organization profile + dynamic prompt compilation", not fine-tuning:

- 50–100 samples are insufficient for safely training a general document model;
- No training-set uploads or training-job wait times;
- When classification or fields change, simply regenerate or edit the profile;
- Profile JSON is auditable, versionable, and rollback-able;
- Daily production calls a fast model, keeping costs predictable.

In the future, vector retrieval, few-shot example selection, or fine-tuned adapters can be added while maintaining profile-format compatibility.

## Organization Profile

The profile is the single organization-specific layer and contains:

- Category codes, display names, and boundaries;
- Positive evidence and exclusion evidence;
- Universal fields and extraction guidelines;
- Naming templates;
- Production model judgment instructions;
- Sample count and profile version.

Real organization profiles must never be committed to a public repository.
