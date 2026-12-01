import unittest
from base64 import b64decode
from hashlib import sha1
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from brain.ado import Azure, Destination, submit
from brain.core import Brain, BrainError
from brain.governance import approve, stage, verified_copy


class FakeAzure:
    repo = "/example-project/_apis/git/repositories/example-repo"
    base = "a" * 40
    tip = "b" * 40

    def __init__(self, plan):
        self.plan = plan
        self.refs = {self.plan["target"]: self.base}
        self.pr = None
        self.body = None
        self.posted = []
        self.fail_pr = False
        self.bad_blob = False

    def ref(self, name):
        return self.refs.get(name)

    def git(self, path, query=None, data=None):
        if data is not None:
            self.posted.append((path, data))
        if path == "pushes":
            add = data["commits"][0]["changes"][0]
            self.body = b64decode(add["newContent"]["content"])
            self.refs[data["refUpdates"][0]["name"]] = self.tip
            return {}
        if path == "pullrequests":
            if data is None:
                return {"value": [self.pr] if self.pr else []}
            if self.fail_pr:
                raise BrainError("Simulated Azure request failure.")
            self.pr = {"pullRequestId": 123, "status": "active"} | data
            return self.pr
        if path.endswith("/changes"):
            return {"changes": [{"changeType": "add", "item": {"path": self.plan["path"]}}]}
        if path.startswith("commits/"):
            return {"parents": [self.base]}
        if path == "items":
            blob = sha1(
                f"blob {len(self.body)}\0".encode() + self.body, usedforsecurity=False
            ).hexdigest()
            return {"objectId": "c" * 40 if self.bad_blob else blob, "gitObjectType": "blob"}
        raise AssertionError(path)


class AzureTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.brain = Brain(Path(temporary.name))
        self.brain.initialize()
        self.destination = Destination("example", "Example Project", "Portable Assets")
        path = self.brain.capture("Personal", "Portable", "Synthetic example.", "portable")
        self.digest = stage(self.brain, path)
        with patch("brain.governance.confirm", return_value=True):
            approve(self.brain, self.digest)
        self.copy = verified_copy(self.brain, self.digest)
        self.plan = self.destination.plan(self.digest)
        self.service = FakeAzure(self.plan)

    def submit(self):
        with (
            patch("brain.ado.Azure", return_value=self.service),
            patch("brain.ado.confirm", return_value=True),
        ):
            return submit(self.brain, self.digest, self.destination, execute=True)

    def test_preview_is_offline(self):
        with patch("brain.ado.Azure") as azure:
            self.assertEqual(
                submit(self.brain, self.digest, self.destination), self.plan | {"mode": "dry-run"}
            )
            azure.assert_not_called()

    def test_declined_submit_never_authenticates(self):
        with patch("brain.ado.Azure") as azure, patch("brain.ado.confirm", return_value=False):
            with self.assertRaises(BrainError):
                submit(self.brain, self.digest, self.destination, execute=True)
            azure.assert_not_called()

    def test_rechecks_local_bytes_before_submission(self):
        (self.brain.root / "Enterprise" / self.copy).write_text("Edited", encoding="utf-8")
        with self.assertRaisesRegex(BrainError, "enterprise copy"):
            self.submit()
        self.assertEqual(self.service.posted, [])

    def test_recovers_an_existing_branch_after_pr_failure(self):
        self.service.fail_pr = True
        with self.assertRaises(BrainError):
            self.submit()
        self.service.fail_pr = False
        receipt = self.submit()
        self.assertEqual(self.submit(), receipt)
        self.assertEqual(receipt["id"], 123)
        self.assertTrue(receipt["draft"])
        self.assertEqual(
            [name for name, _ in self.service.posted], ["pushes", "pullrequests", "pullrequests"]
        )
        push = self.service.posted[0][1]
        self.assertEqual(
            push["refUpdates"],
            [
                {"name": self.plan["source"], "oldObjectId": self.service.base},
            ],
        )
        self.assertEqual(len(push["commits"][0]["changes"]), 1)
        events = {event["action"] for event in self.brain.audit("Enterprise")}
        self.assertTrue({"ado-intent", "ado-failed", "ado-open"} <= events)

    def test_refuses_altered_promotion_branch(self):
        self.service.bad_blob = True
        with self.assertRaisesRegex(BrainError, "differs"):
            self.submit()
        self.assertEqual([name for name, _ in self.service.posted], ["pushes"])

    def test_refuses_public_project(self):
        with (
            patch("brain.ado.get_token", return_value="synthetic"),
            patch.object(Azure, "request", return_value={"visibility": "public"}) as request,
        ):
            with self.assertRaisesRegex(BrainError, "verified private"):
                Azure(self.destination)
            request.assert_called_once()

    def test_rejects_untrusted_destination_elements(self):
        for destination in (
            ("external.example", "Example", "Example", "main"),
            ("example", "..", "Example", "main"),
            ("example", "Example", "name?token=x", "main"),
            ("example", "Example", "Example", "main\nspoof"),
        ):
            with self.subTest(destination=destination), self.assertRaises(BrainError):
                Destination(*destination)
