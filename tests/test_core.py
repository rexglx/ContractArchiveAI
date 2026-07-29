import json
import tempfile
import unittest
from pathlib import Path

from adaptive_archive.privacy import redact_sensitive_text
from adaptive_archive.production import build_filename, processed_keys, safe_name
from adaptive_archive.profile import compile_production_prompt, load_profile


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.profile = load_profile(
            Path(__file__).resolve().parents[1] / "profiles" / "example_profile.json"
        )

    def test_sensitive_values_are_redacted(self):
        text = "联系人13812345678，邮箱demo@example.com，身份证110101199001011234"
        result = redact_sensitive_text(text)
        self.assertNotIn("13812345678", result)
        self.assertNotIn("demo@example.com", result)
        self.assertNotIn("110101199001011234", result)

    def test_prompt_contains_profile_taxonomy(self):
        prompt = compile_production_prompt(self.profile)
        self.assertIn("SALES_CONTRACT", prompt)
        self.assertIn("不可信数据", prompt)

    def test_filename_uses_profile_template(self):
        result = {
            "category_label": "销售合同",
            "document_number": "HT-2026-001",
            "secondary_entity": "示例客户有限公司",
        }
        self.assertEqual(
            build_filename(result, self.profile),
            "销售合同_HT-2026-001_示例客户有限公司",
        )

    def test_filename_removes_windows_invalid_characters(self):
        self.assertEqual(safe_name('A<B>C:"D"'), "A_B_C__D")

    def test_processed_records_enable_resume(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            row = {
                "status": "SUCCESS",
                "source_filename": "sample.pdf",
                "file_sha256": "abc",
            }
            (output / "records.jsonl").write_text(
                json.dumps(row) + "\n", encoding="utf-8"
            )
            self.assertIn("sample.pdf|abc", processed_keys(output))


if __name__ == "__main__":
    unittest.main()
