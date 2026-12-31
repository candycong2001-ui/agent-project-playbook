from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.check_mcp_paths import check_paths

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check_mcp_paths.py"


class CheckMcpPathsTests(unittest.TestCase):
    def test_only_local_absolute_paths_are_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = str(Path(tmp) / "missing")
            config = {
                "mcp_servers": {
                    "working": {"command": str(SCRIPT), "cwd": tmp},
                    "disabled": {"command": missing, "enabled": False},
                    "remote": {"url": "https://example.org"},
                    "on_path": {"command": "sample"},
                    "broken": {"command": tmp, "cwd": missing},
                },
                "marketplaces": {
                    "local": {"source_type": "local", "source": missing},
                    "remote": {"source_type": "git", "source": missing},
                },
            }
            self.assertEqual(
                check_paths(config),
                [
                    "mcp_servers.broken: missing command",
                    "mcp_servers.broken: missing cwd",
                    "marketplaces.local: missing local source",
                ],
            )

    @unittest.skipIf(sys.version_info < (3, 11), "requires tomllib")
    def test_reports_no_config_values_and_does_not_execute_commands(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            target = folder / "config.toml"
            hidden = "private-example-value"
            sample = (
                f'[mcp_servers.demo]\ncommand = "{sys.executable}"\n'
                f"args = [\"-c\", \"open('ran', 'w')\"]\n"
                f'[mcp_servers.demo.env]\nSAMPLE = "{hidden}"\n'
            )
            broken = (
                f'[marketplaces.example]\nsource_type = "local"\nsource = "{folder / hidden}"\n'
            )
            for content, code in ((sample, 0), (sample + broken, 1), (sample + hidden, 2)):
                target.write_text(content, encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), str(target)],
                    cwd=folder,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertNotIn(hidden, result.stdout + result.stderr)
                self.assertEqual(target.read_text(encoding="utf-8"), content)
                self.assertEqual(list(folder.iterdir()), [target])
