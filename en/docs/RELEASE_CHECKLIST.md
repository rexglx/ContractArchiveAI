# Release Checklist

## Local Verification

- [ ] Install dependencies with the minimum supported Python version;
- [ ] Run `python scripts/prepublish_check.py`;
- [ ] Run `python scripts/diagnose_paths.py`;
- [ ] Run `python -m unittest discover -s tests -v`;
- [ ] Complete one full profile-learning + daily-archiving round with entirely fictional PDFs;
- [ ] Confirm Git status shows no `.env`, PDFs, profiles, logs, or audit records;
- [ ] Confirm README, version number, and CHANGELOG are consistent.

## GitHub Settings

- [ ] Enable Secret scanning and Push protection;
- [ ] Enable Private vulnerability reporting;
- [ ] Protect the default branch and require CI passing;
- [ ] Verify Issue and Pull Request templates;
- [ ] Create a `v0.2.0` tag and Release with a CHANGELOG summary.

## Compliance Confirmation

- [ ] Internal authorization to open-source the relevant code has been obtained;
- [ ] No employer or client proprietary code, data, or classification rules are included;
- [ ] Screenshots, example profiles, and demo files are fictional or authorized;
- [ ] Third-party API, SDK, and model service terms have been confirmed as suitable for the intended use.
