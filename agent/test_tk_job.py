import os
from pathlib import Path
import subprocess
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

    def test_failure_closes_session_and_reports_failed(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Test" / ".git").mkdir(parents=True)
            previous = Path.cwd()
            with patch.object(tk_job, "call") as call, patch.object(tk_job, "api") as api, \
                    patch.object(tk_job, "run", side_effect=tk_job.Failure("Abbruch")):
                tk_job.execute(root, {"id": "job", "project": "Test", "prompt": "Prüfe", "profile": "lesen"})
            session = call.call_args_list[0].args[1]["session"]
            api.assert_called_once_with(f"/sessions/{session}/close", {})
            self.assertEqual(call.call_args.args, ("/jobs/job/state",
                                                   {"state": "failed", "session": session, "summary": "Abbruch"},
                                                   float("inf")))
            self.assertEqual(Path.cwd(), previous)

            with patch.object(tk_job, "call") as call, patch.object(tk_job, "api") as api:
                tk_job.execute(root, {"id": "job", "project": "Fehlt", "prompt": "Prüfe", "profile": "lesen"})
            api.assert_not_called()
            self.assertEqual(call.call_args.args[1]["state"], "failed")
            self.assertNotIn("session", call.call_args.args[1])


class MorningReviewTest(unittest.TestCase):
    def test_queues_five_recent_repos_and_skips_failures(self):
        with TemporaryDirectory() as directory:
            root = Path(directory) / "repositories"
            root.mkdir()
            names = ["0bad name", "0old", "A", "B", "Broken", "C", "D", "E", "F"]
            for name in names:
                (root / name).mkdir()
                git = ["git", "-C", str(root / name), "-c", "user.name=Test", "-c", "user.email=test@example.org"]
                subprocess.run(git[:3] + ["init", "-q"], check=True)
                date = "2020-01-01T00:00:00" if name == "0old" else ""
                subprocess.run(git + ["commit", "-q", "--allow-empty", "-m", "Test"], check=True,
                               env={**os.environ, "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date} if date
                               else None)
            (root / "0alias").symlink_to(root / "A", target_is_directory=True)
            log = Path(directory) / "log"
            command = Path(directory) / "tk-job"
            command.write_text(f'#!/bin/sh\necho "$2 $*" >> "{log}"\n[ "$2" != Broken ]\n')
            command.chmod(0o700)
            result = subprocess.run(["sh", str(Path(__file__).with_name("tk_morning_review.sh"))], env={
                **os.environ, "LC_ALL": "C", "TK_JOB_COMMAND": str(command), "TK_REPOSITORIES": str(root)})
            self.assertEqual(result.returncode, 1)
            lines = log.read_text().splitlines()
            self.assertEqual([line.split()[0] for line in lines], ["A", "B", "Broken", "C", "D", "E"])
            self.assertTrue(all(line.endswith("--profil bearbeiten --source cron") for line in lines))
