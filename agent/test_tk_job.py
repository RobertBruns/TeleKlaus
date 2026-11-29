from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import tk_job


class JobTest(unittest.TestCase):
    def test_project_must_be_a_local_repo(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "Test.repo"
            (project / ".git").mkdir(parents=True)
            (root / "alias").symlink_to(project, target_is_directory=True)
            self.assertEqual(tk_job.project_names(root), ["Test.repo"])
            for invalid in (".", "..", "../Test.repo", "alias", "missing"):
                with self.subTest(invalid=invalid), self.assertRaises(tk_job.Failure):
                    tk_job.project_path(root, invalid)

    def test_run_with_profile_and_recorded_session(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Test" / ".git").mkdir(parents=True)
            for profile, tools in tk_job.PROFILES.items():
                with self.subTest(profile=profile), patch.object(tk_job, "call") as call, \
                        patch.object(tk_job, "run", return_value="Fertig") as run:
                    tk_job.execute(root, {"id": "job", "project": "Test", "prompt": "Prüfe", "profile": profile})
                    session = call.call_args_list[0].args[1]["session"]
                    self.assertEqual(run.call_args.kwargs["session"], session)
                    self.assertEqual(run.call_args.args[3], tools)
                    self.assertEqual(call.call_args.args[1], {"state": "done", "session": session, "summary": "Fertig"})
        self.assertNotIn("Bash", tk_job.PROFILES["lesen"][1])
        self.assertIn("--permission-mode", tk_job.PROFILES["bearbeiten"])
