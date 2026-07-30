import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from adaptive_archive import config as config_module
from adaptive_archive.config import application_dir, ensure_work_directories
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

    def test_fresh_runtime_directories_are_created(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder) / "new-home"
            directories = ensure_work_directories(base)
            self.assertEqual(
                set(directories),
                {"samples", "profiles", "input", "output"},
            )
            self.assertTrue(all(path.is_dir() for path in directories.values()))

    def test_application_home_environment_override(self):
        with tempfile.TemporaryDirectory() as folder:
            expected = Path(folder) / "portable-home"
            with mock.patch.dict(
                os.environ,
                {"CONTRACT_ARCHIVE_HOME": str(expected)},
                clear=False,
            ):
                self.assertEqual(application_dir(), expected.resolve())
                self.assertTrue((expected / "input").is_dir())
                self.assertTrue((expected / "output").is_dir())

    def test_read_only_install_falls_back_to_user_data(self):
        with tempfile.TemporaryDirectory() as folder:
            preferred = Path(folder) / "read-only-install"
            fallback = Path(folder) / "user-data"
            with (
                mock.patch.dict(
                    os.environ,
                    {"CONTRACT_ARCHIVE_HOME": ""},
                    clear=False,
                ),
                mock.patch.object(
                    config_module,
                    "install_dir",
                    return_value=preferred,
                ),
                mock.patch.object(
                    config_module,
                    "user_data_dir",
                    return_value=fallback,
                ),
                mock.patch.object(
                    config_module,
                    "is_writable_directory",
                    side_effect=lambda path: path == fallback,
                ),
            ):
                self.assertEqual(application_dir(), fallback)
                self.assertTrue((fallback / "samples").is_dir())
                self.assertTrue((fallback / "profiles").is_dir())

    def test_package_install_uses_user_data_even_if_site_packages_is_writable(self):
        with tempfile.TemporaryDirectory() as folder:
            installed_package_root = Path(folder) / "site-packages"
            installed_package_root.mkdir()
            fallback = Path(folder) / "user-data"
            with (
                mock.patch.dict(
                    os.environ,
                    {"CONTRACT_ARCHIVE_HOME": ""},
                    clear=False,
                ),
                mock.patch.object(
                    config_module,
                    "install_dir",
                    return_value=installed_package_root,
                ),
                mock.patch.object(
                    config_module,
                    "user_data_dir",
                    return_value=fallback,
                ),
            ):
                self.assertEqual(application_dir(), fallback)
                self.assertFalse((installed_package_root / "input").exists())
                self.assertTrue((fallback / "input").is_dir())


if __name__ == "__main__":
    unittest.main()
