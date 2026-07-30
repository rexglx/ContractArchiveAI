# Contributing

We welcome general-purpose improvements, tests, documentation, and new model adapters.

Before submitting:

1. Use fictional or sanitized data only;
2. Run `python scripts/prepublish_check.py`;
3. Run `python -m unittest discover -s tests -v`;
4. Do not hard-code any organization's name, numbering scheme, or business classification into core code;
5. New models must be injected via configuration and include offline unit tests.

For significant behavioral changes, we recommend starting with an Issue.
Pull Requests should be focused on a single topic and describe the use case,
implementation approach, and verification method. By submitting, you agree to
license your contribution under this project's MIT License.
