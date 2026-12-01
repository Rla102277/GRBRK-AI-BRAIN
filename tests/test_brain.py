import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from brain.core import Brain, BrainError
from brain.governance import approve, reject, stage, verified_copy


class BrainTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.brain = Brain(Path(temp.name))
        self.brain.initialize()

    def sample(self, text="A reusable method"):
        return self.brain.capture("Personal", "Example", text, "portable")

    def test_search_refreshes_and_is_vault_scoped(self):
        note = self.sample()
        self.assertEqual(self.brain.search("Personal", '"reusable method"')[0]["path"], note)
        self.assertEqual(self.brain.search("Enterprise", "reusable"), [])
        (self.brain.root / "Personal" / note).unlink()
        self.assertEqual(self.brain.search("Personal", "reusable"), [])

    def test_promotion_requires_approval_and_records_receipt(self):
        digest = stage(self.brain, self.sample())
        with self.assertRaises(BrainError):
            verified_copy(self.brain, digest)
        with patch("brain.governance.confirm", return_value=False), self.assertRaises(BrainError):
            approve(self.brain, digest)
        with patch("brain.governance.confirm", return_value=True):
            approve(self.brain, digest)
        path = verified_copy(self.brain, digest)
        self.assertEqual(path, verified_copy(self.brain, digest))
        self.assertTrue((self.brain.root / "Enterprise" / path).is_file())
        self.assertIn(
            "publish-local", {event["action"] for event in self.brain.audit("Enterprise")}
        )

    def test_policy_rejects_links_and_credentials(self):
        for value in ("See [[Private Note]]", "password: generated-example", "![x](./image.png)"):
            with self.subTest(value=value), self.assertRaises(BrainError):
                stage(self.brain, self.sample(value))

    def test_reads_refuse_symlinks_even_inside_vault(self):
        note = self.sample()
        (self.brain.root / "Personal" / "alias.md").symlink_to(note)
        with self.assertRaises(BrainError):
            self.brain.read_note("Personal", "alias.md")
        self.assertEqual(len(self.brain.search("Personal", "reusable")), 1)

    def test_legacy_queue_ignores_case_aliases(self):
        directory = self.brain.root / "Personal" / "10-publish-queue"
        directory.mkdir()
        (directory / "snapshot.md").write_text("quartz legacy", encoding="utf-8")
        with self.assertRaises(BrainError):
            self.brain.read_note("Personal", "10-publish-queue/snapshot.md")
        self.assertEqual(self.brain.search("Personal", "quartz"), [])

    def test_restricted_note_is_excluded(self):
        path = self.brain.capture("Personal", "Example", "quartz", "restricted")
        self.assertEqual(self.brain.search("Personal", "quartz"), [])
        with self.assertRaises(BrainError):
            self.brain.retrieve("Personal", path)

    def test_rejected_candidate_cannot_be_approved_or_copied(self):
        digest = stage(self.brain, self.sample())
        with patch("brain.governance.confirm", return_value=True):
            reject(self.brain, digest)
        with self.assertRaises(BrainError):
            approve(self.brain, digest)
        with self.assertRaises(BrainError):
            verified_copy(self.brain, digest)

    def test_init_reuses_existing_vault(self):
        home = self.brain.root / "Personal" / "Home.md"
        home.write_text("Existing dashboard", encoding="utf-8")
        self.brain.initialize()
        self.assertEqual(home.read_text(encoding="utf-8"), "Existing dashboard")
        self.assertTrue((self.brain.root / "Personal/.cursor/rules/brain.mdc").is_file())
