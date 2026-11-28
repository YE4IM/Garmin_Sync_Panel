"""
Unit tests for root CLI path resolution, sync CLI safeguards, and FIT generation.
"""

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parents[2]
SUBPROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = SUBPROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class TestRootEntrypoint(unittest.TestCase):
    """Tests for repository root main.py wrapper."""

    def setUp(self):
        self.root_main = _load_module("repo_root_main", REPO_ROOT / "main.py")

    def test_resolve_cli_paths_separate_and_equals_args(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cwd = Path(tmpdir)
            argv = [
                "--config",
                "garmin-weight-sync/users.json",
                "--output-dir=custom/fit",
                "--sync",
                "--limit",
                "5",
            ]
            resolved = self.root_main._resolve_cli_paths(argv, cwd)
            self.assertEqual(
                resolved,
                [
                    "--config",
                    str((cwd / "garmin-weight-sync/users.json").resolve()),
                    f"--output-dir={(cwd / 'custom/fit').resolve()}",
                    "--sync",
                    "--limit",
                    "5",
                ],
            )

    def test_resolve_cli_paths_preserves_absolute_path(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cwd = Path(tmpdir)
            abs_config = str((cwd / "other" / "users.json").resolve())
            resolved = self.root_main._resolve_cli_paths(
                ["--config", abs_config, "--fit"], cwd
            )
            self.assertEqual(resolved, ["--config", abs_config, "--fit"])

    def test_main_changes_cwd_and_forwards_resolved_args(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            caller_cwd = Path(tmpdir).resolve()
            prev_cwd = Path.cwd()
            prev_argv = sys.argv[:]
            captured = {}

            def fake_run_path(script_path, run_name=None):
                captured["script_path"] = script_path
                captured["run_name"] = run_name
                captured["cwd"] = Path.cwd().resolve()
                captured["argv"] = sys.argv[:]

            try:
                os.chdir(caller_cwd)
                sys.argv = [
                    str(REPO_ROOT / "main.py"),
                    "--config",
                    "rel/users.json",
                    "--sync",
                ]
                with patch.object(self.root_main.runpy, "run_path", side_effect=fake_run_path):
                    self.root_main.main()
            finally:
                os.chdir(prev_cwd)
                sys.argv = prev_argv

            self.assertEqual(captured["cwd"], SUBPROJECT_ROOT.resolve())
            self.assertEqual(captured["run_name"], "__main__")
            self.assertEqual(
                captured["argv"],
                [
                    str(SRC_DIR / "main.py"),
                    "--config",
                    str((caller_cwd / "rel/users.json").resolve()),
                    "--sync",
                ],
            )


class TestSyncCliBehavior(unittest.TestCase):
    """Tests for garmin-weight-sync/src/main.py."""

    def _import_sync_main(self):
        try:
            return _load_module("weight_sync_main", SRC_DIR / "main.py")
        except ModuleNotFoundError as exc:
            self.skipTest(f"Missing runtime dependency for CLI test: {exc}")

    def test_creates_nested_template_config_when_missing(self):
        sync_main = self._import_sync_main()
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = Path(tmpdir) / "nested" / "users.json"
            with patch.object(sys, "argv", ["main.py", "--config", str(config_file)]):
                sync_main.main()

            self.assertTrue(config_file.exists())
            data = json.loads(config_file.read_text(encoding="utf-8"))
            self.assertIn("users", data)
            self.assertEqual(len(data["users"]), 1)

    def test_auto_creates_data_dir_and_isolates_garmin_client_per_user(self):
        sync_main = self._import_sync_main()
        with tempfile.TemporaryDirectory() as tmpdir:
            work_dir = Path(tmpdir)
            config_file = work_dir / "users.json"
            config_file.write_text(
                json.dumps(
                    {
                        "users": [
                            {
                                "username": "alice",
                                "model": "yunmai.scales.ms103",
                                "token": {
                                    "userId": "1001",
                                    "passToken": "tok-a",
                                    "ssecurity": "sec-a",
                                },
                                "garmin": {
                                    "email": "alice@example.com",
                                    "password": "pw-a",
                                    "domain": "CN",
                                },
                            },
                            {
                                "username": "bob",
                                "model": "yunmai.scales.ms103",
                                "token": {
                                    "userId": "1002",
                                    "passToken": "tok-b",
                                    "ssecurity": "sec-b",
                                },
                                "garmin": {
                                    "email": "bob@example.com",
                                    "password": "pw-b",
                                    "domain": "COM",
                                },
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )

            sample_weight = [
                {
                    "Date": "2026-11-28 08:00:00",
                    "Timestamp": 1795824000,
                    "Weight": 68.5,
                    "BMI": 22.1,
                }
            ]

            created_garmin_clients = []

            def make_xiaomi_client(username):
                client = MagicMock()
                client.login_from_token.return_value = None
                client.get_model_weights.return_value = sample_weight
                return client

            def make_garmin_client(email, password, auth_domain="CN"):
                client = MagicMock()
                client.email = email
                client.password = password
                client.auth_domain = auth_domain
                client.login.return_value = True
                client.upload_fit.return_value = "SUCCESS"
                created_garmin_clients.append(client)
                return client

            def fake_create_fit(weights, output_filename, filter_config=None):
                out = Path(output_filename)
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(b"FIT")
                return out

            prev_cwd = Path.cwd()
            try:
                os.chdir(work_dir)
                with (
                    patch.object(sys, "argv", ["main.py", "--config", str(config_file), "--sync"]),
                    patch.object(sync_main, "XiaomiClient", side_effect=make_xiaomi_client),
                    patch.object(sync_main, "GarminClient", side_effect=make_garmin_client),
                    patch.object(sync_main, "create_weight_fit_file", side_effect=fake_create_fit),
                    patch.object(sync_main.time, "sleep") as mock_sleep,
                ):
                    sync_main.main()
            finally:
                os.chdir(prev_cwd)

            # data/ directory was auto-created and both users' JSON files were written
            self.assertTrue((work_dir / "data" / "weight_data_alice.json").exists())
            self.assertTrue((work_dir / "data" / "weight_data_bob.json").exists())

            # Each user initialized their own GarminClient with their own credentials
            self.assertEqual(len(created_garmin_clients), 2)
            self.assertEqual(
                [(c.email, c.auth_domain) for c in created_garmin_clients],
                [("alice@example.com", "CN"), ("bob@example.com", "COM")],
            )
            self.assertEqual(created_garmin_clients[0].upload_fit.call_count, 1)
            self.assertEqual(created_garmin_clients[1].upload_fit.call_count, 1)

            # Only slept between users, not after the final user
            mock_sleep.assert_called_once_with(5)


class TestFitGenerator(unittest.TestCase):
    """Tests for garmin/fit_generator.py."""

    def test_fit_generation_omits_metabolic_age(self):
        try:
            from fit_tool.data_message import DataMessage
            from fit_tool.fit_file import FitFile
            from garmin.fit_generator import create_weight_fit_file
            from garmin.weight_scale_message import (
                WeightScaleMessage,
                WeightScaleMetabolicAgeField,
            )
        except ModuleNotFoundError as exc:
            self.skipTest(f"Missing runtime dependency for FIT test: {exc}")

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "sub" / "test.fit"
            weights = [
                {
                    "Date": "2026-11-28 08:00:00",
                    "Timestamp": 1795824000,
                    "Weight": 70.2,
                    "BMI": 23.1,
                    "BodyFat": 16.5,
                    "BodyWater": 57.0,
                    "BoneMass": 2.9,
                    "MetabolicAge": 26,
                    "MuscleMass": 31.2,
                    "VisceralFat": 6,
                    "BasalMetabolism": 1620,
                }
            ]
            created = create_weight_fit_file(weights, out_path)
            self.assertEqual(created, out_path)
            self.assertTrue(out_path.exists())
            self.assertGreater(out_path.stat().st_size, 0)

            fit_file = FitFile.from_file(str(out_path))
            weight_records = [
                rec.message
                for rec in fit_file.records
                if isinstance(rec.message, DataMessage)
                and getattr(rec.message, "global_id", None) == WeightScaleMessage.ID
            ]
            self.assertEqual(len(weight_records), 1)
            mesg = weight_records[0]
            # WeightScaleMetabolicAgeField must be omitted/unset
            metabolic_field = mesg.get_field(WeightScaleMetabolicAgeField.ID)
            self.assertTrue(
                metabolic_field is None or not metabolic_field.is_valid()
            )


if __name__ == "__main__":
    unittest.main()
