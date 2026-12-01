import importlib.util
import json
import sys
import tarfile
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SPEC = importlib.util.spec_from_file_location(
    "grbrk_install", Path(__file__).resolve().parents[1] / "scripts" / "install.py"
)
install = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = install
SPEC.loader.exec_module(install)


class ClassifyTests(unittest.TestCase):
    def test_brain_entries_are_classified(self):
        legacy = {"mcpServers": {"brain": {"args": ["/x/Brain/mcp_brain.py", "Personal"]}}}
        packaged = {"mcpServers": {"brain": {"args": ["-m", "brain", "mcp", "Personal"]}}}
        capture = {
            "mcpServers": {"brain": {"args": ["-m", "brain", "mcp", "Personal", "--allow-capture"]}}
        }
        custom = {"mcpServers": {"brain": {"args": ["other.js"]}}}
        self.assertEqual(install.classify_brain_entry({}), "missing")
        self.assertEqual(install.classify_brain_entry(legacy), "legacy")
        self.assertEqual(install.classify_brain_entry(packaged), "packaged")
        self.assertEqual(install.classify_brain_entry(capture), "packaged-capture")
        self.assertEqual(install.classify_brain_entry(custom), "custom")


class BackupTests(unittest.TestCase):
    def test_backup_keeps_notes_and_skips_environments(self):
        with TemporaryDirectory() as temporary:
            home = Path(temporary) / "Brain"
            (home / "Personal").mkdir(parents=True)
            (home / "Personal" / "note.md").write_text("synthetic", encoding="utf-8")
            (home / ".brain-venv" / "bin").mkdir(parents=True)
            (home / ".brain-venv" / "bin" / "python").write_text("x", encoding="utf-8")
            target = install.backup_home(home, Path(temporary) / "backups", "test")
            with tarfile.open(target) as tar:
                names = tar.getnames()
            self.assertIn("Brain/Personal/note.md", names)
            self.assertFalse(any(".brain-venv" in n for n in names))

    def test_checksums_ignore_git_and_mcp_config(self):
        with TemporaryDirectory() as temporary:
            home = Path(temporary)
            (home / "Personal" / ".git").mkdir(parents=True)
            (home / "Personal" / ".git" / "HEAD").write_text("ref", encoding="utf-8")
            (home / "Personal" / ".cursor").mkdir()
            (home / "Personal" / ".cursor" / "mcp.json").write_text(
                json.dumps({}), encoding="utf-8"
            )
            (home / "Personal" / "Home.md").write_text("# Home", encoding="utf-8")
            self.assertEqual(list(install.vault_files(home)), ["Personal/Home.md"])


class GuardTests(unittest.TestCase):
    def test_refuses_home_folder_and_checkout(self):
        with self.assertRaises(SystemExit):
            install.guard_home(Path.home().resolve())
        with self.assertRaises(SystemExit):
            install.guard_home(install.REPO / "Brain")

    def test_dry_run_changes_nothing(self):
        with TemporaryDirectory() as temporary:
            home = Path(temporary) / "Brain"
            code = install.main(["--home", str(home), "--dry-run", "--yes", "--no-skills"])
            self.assertEqual(code, 0)
            self.assertFalse(home.exists())


if __name__ == "__main__":
    unittest.main()
