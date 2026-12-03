"""Guard regressions for the runner; no Rust build or network is performed.

The retained native observations supply the acceptance counterexamples. These
tests exercise report protection and verdict propagation, not native behavior.
"""

from contextlib import redirect_stdout
from copy import deepcopy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock


REPOSITORY = Path(__file__).resolve().parents[1]
SCRIPT = REPOSITORY / "scripts/run_native_reader.py"
spec = importlib.util.spec_from_file_location("native_reader_runner_guards", SCRIPT)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class NativeReaderRunnerGuardTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.source = self.root / "source"
        self.source.mkdir()
        self.report = self.root / "observations.json"

    def arguments(self, report=None):
        return [
            "--source-checkout", str(self.source),
            "--build-dir", str(self.root / "build"),
            "--cargo", str(self.root / "tools/cargo"),
            "--rustc", str(self.root / "tools/rustc"),
            "--report", str(self.report if report is None else report),
        ]

    def invoke(self, report=None):
        output = io.StringIO()
        with redirect_stdout(output):
            code = runner.main(self.arguments(report))
        return code, json.loads(output.getvalue())

    def retained_case(self, case_id):
        path = REPOSITORY / "docs/progress/native-reader-results-2026-12-03.json"
        record = json.loads(path.read_bytes())
        return deepcopy(next(case for case in record["cases"] if case["id"] == case_id))

    def accept_through_main(self, case):
        # Re-evaluate the native oracle from the recorded observation. The
        # altered-oracle test must not trust its previously stored match flag.
        case["expected_native_matches"] = not runner.subset_failures(
            case["expected_native"], case["native"]
        )

        def complete_observations(_args, report):
            report.update(inputs_unchanged=True, source_unchanged=True, cases=[case])
            runner.accept_observations(report)

        with mock.patch.object(runner, "execute", side_effect=complete_observations):
            code, console = self.invoke()
        return code, console, json.loads(self.report.read_bytes())

    def test_forbidden_report_destinations_preserve_inputs_without_starting_work(self):
        corpus = self.root / "corpus"
        fixtures = corpus / "fixtures"
        fixtures.mkdir(parents=True)
        manifest = corpus / "cases.json"
        protected = [manifest, fixtures / "plain.json", self.source / "record.json"]
        sentinel = b'{"sentinel":"must remain unchanged"}\n'
        for path in protected:
            path.write_bytes(sentinel)

        with mock.patch.object(runner, "MANIFEST", manifest):
            for path in protected:
                with self.subTest(destination=path.name):
                    with mock.patch.object(runner, "execute") as execute, \
                            mock.patch.object(runner, "write_report") as write:
                        code, console = self.invoke(path)
                    self.assertEqual(code, 2)
                    self.assertEqual(console["failure"]["code"], "REPORT_PATH_INVALID")
                    self.assertEqual(path.read_bytes(), sentinel)
                    execute.assert_not_called()
                    write.assert_not_called()

    def test_wrong_source_pin_fails_before_any_compiler_command(self):
        sentinel = self.source / "preserved.txt"
        sentinel.write_bytes(b"original source bytes\n")
        calls = []

        def git_metadata(_instance, _label, arguments, _cwd, **_kwargs):
            arguments = [str(argument) for argument in arguments]
            calls.append(arguments)
            self.assertEqual(arguments[0], "git", "source failure must precede compilation")
            if arguments == ["git", "rev-parse", "HEAD"]:
                return ("0" * 40 + "\n").encode()
            if arguments == ["git", "rev-parse", "HEAD^{tree}"]:
                return ("1" * 40 + "\n").encode()
            self.assertEqual(arguments, ["git", "status", "--porcelain=v1", "--untracked-files=no"])
            return b""

        with mock.patch.object(runner.Runner, "command", autospec=True, side_effect=git_metadata):
            code, console = self.invoke()
        recorded = json.loads(self.report.read_bytes())
        self.assertEqual(code, 2)
        self.assertEqual(console["status"], "failed")
        self.assertEqual(recorded["failure"]["code"], "SOURCE_REVISION_MISMATCH")
        self.assertEqual(recorded["status"], "failed")
        self.assertNotIn("native_tests", recorded)
        self.assertTrue(calls)
        self.assertTrue(all(arguments[0] == "git" for arguments in calls))
        self.assertEqual(sentinel.read_bytes(), b"original source bytes\n")

    def test_changed_native_oracle_produces_nonzero_failed_report(self):
        case = self.retained_case("plain-positive")
        positive_code, _, positive = self.accept_through_main(deepcopy(case))
        self.assertEqual(positive_code, 0)
        self.assertEqual(positive["status"], "passed")

        case["expected_native"]["projection"] = "a contradictory test expectation"
        code, console, recorded = self.accept_through_main(case)
        self.assertEqual(code, 2)
        self.assertEqual(console["status"], "failed")
        self.assertEqual(recorded["status"], "failed")
        self.assertEqual(recorded["failure"]["code"], "OBSERVATION_EXPECTATION_MISMATCH")
        self.assertFalse(recorded["cases"][0]["expected_native_matches"])
        self.assertEqual(recorded["cases"][0]["native"]["projection"], "x")

    def test_expected_native_refusal_is_a_successful_observation(self):
        case = self.retained_case("base64-invalid-no-fallback")
        self.assertEqual(case["native"]["verification"]["status"], "refused")
        code, console, recorded = self.accept_through_main(case)
        self.assertEqual(code, 0)
        self.assertEqual(console["status"], "passed")
        self.assertEqual(recorded["status"], "passed")
        self.assertEqual(recorded["execution_authority"], "not_assessed")
        self.assertEqual(recorded["integrated_task"], "not_run")


if __name__ == "__main__":
    unittest.main()
