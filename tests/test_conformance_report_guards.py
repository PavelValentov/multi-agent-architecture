"""Prevent review reports from overwriting another corpus before work starts.

These regressions reproduce the output-path issue found during peer review.
Temporary corpus files make a failed guard safe to diagnose. No compiler, HTTP
server, upstream checkout mutation or native runtime is exercised by this file.
"""

from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock


REPOSITORY = Path(__file__).resolve().parents[1]


def load_runner(name, relative):
    spec = importlib.util.spec_from_file_location(name, REPOSITORY / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CANDIDATE = load_runner("candidate_report_guard", "conformance/pr273_candidate/run.py")
IDENTITY = load_runner("identity_report_guard", "conformance/task_identity/run.py")
REPAIR = load_runner("repair_report_guard", "conformance/task_identity/run_guard.py")


class ConformanceReportGuardTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.owned = self.root / "architecture/conformance/owned"
        self.peer = self.root / "architecture/conformance/peer"
        self.source = self.root / "source"
        for directory in (self.owned, self.peer, self.source):
            directory.mkdir(parents=True)
        self.sentinel = b'{"expected":"retain original corpus bytes"}\n'
        self.protected = [self.owned / "cases.json", self.peer / "results-control.json"]
        for path in self.protected:
            path.write_bytes(self.sentinel)
        self.alias = self.owned / "results-guard-alias.json"
        self.alias.symlink_to(self.protected[1])

    def arguments(self, destination):
        return [
            "--source-checkout", str(self.source),
            "--build-dir", str(self.root / "build"),
            "--cargo", str(self.root / "tools/cargo"),
            "--rustc", str(self.root / "tools/rustc"),
            "--report", str(destination),
        ]

    def assert_destinations_refused(self, module, owned_name, operation, code_key, code, extra=()):
        for destination in [*self.protected, self.alias]:
            with self.subTest(destination=str(destination.relative_to(self.root))):
                output = io.StringIO()
                with mock.patch.object(module, owned_name, self.owned), \
                        mock.patch.object(module, operation, side_effect=AssertionError("work started")) as work, \
                        mock.patch("subprocess.Popen", side_effect=AssertionError("subprocess started")) as child, \
                        redirect_stdout(output):
                    exit_code = module.main([*self.arguments(destination), *extra])
                self.assertEqual(exit_code, 2)
                self.assertEqual(json.loads(output.getvalue())[code_key], code)
                work.assert_not_called()
                child.assert_not_called()
                for protected in self.protected:
                    self.assertEqual(protected.read_bytes(), self.sentinel)
                self.assertTrue(self.alias.is_symlink())
                self.assertFalse((self.root / "build").exists())

    def test_candidate_report_cannot_replace_own_or_peer_corpus(self):
        self.assert_destinations_refused(
            CANDIDATE, "OWNED", "execute", "failure", "REPORT_PATH_INVALID",
            ("--exclusive-source",),
        )

    def test_baseline_identity_report_cannot_replace_own_or_peer_corpus(self):
        self.assert_destinations_refused(
            IDENTITY, "ROOT", "run", "code", "OUTPUT_PATH_INVALID",
        )

    def test_repair_report_cannot_replace_own_or_peer_corpus(self):
        self.assert_destinations_refused(
            REPAIR, "ROOT", "run", "code", "OUTPUT_PATH_INVALID",
        )

    def test_candidate_requires_coordinated_checkout_before_work(self):
        output = io.StringIO()
        with mock.patch.object(CANDIDATE, "OWNED", self.owned), \
                mock.patch.object(CANDIDATE, "execute") as work, \
                mock.patch("subprocess.Popen") as child, redirect_stdout(output):
            exit_code = CANDIDATE.main(self.arguments(self.owned / "results-control.json"))
        self.assertEqual(exit_code, 2)
        self.assertEqual(json.loads(output.getvalue())["failure"], "EXCLUSIVE_HANDOFF_REQUIRED")
        work.assert_not_called()
        child.assert_not_called()
        self.assertFalse((self.owned / "results-control.json").exists())


if __name__ == "__main__":
    unittest.main()
