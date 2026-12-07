"""Check where Make sends scratch and caches on a managed host."""

import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRINT = 'show:\n\t@printf "%s\\n" "$$TMPDIR" "$$UV_CACHE_DIR"\n'


def make_values(**variables):
    environment = {
        key: value
        for key, value in os.environ.items()
        if key not in {"ZEO_ROOT", "TMPDIR", "UV_CACHE_DIR", "MAKEFLAGS", "MFLAGS"}
    }
    environment.update(variables)
    result = subprocess.run(
        ["make", "-s", "-f", "Makefile", "-f", "-", "show"],
        cwd=ROOT,
        env=environment,
        input=PRINT,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.split("\n")[:2]


class MakeEnvironmentTests(unittest.TestCase):
    def test_outside_paths_move_under_the_managed_root(self):
        values = make_values(ZEO_ROOT="/managed", TMPDIR="/elsewhere")
        self.assertEqual(values, ["/managed/tmp", "/managed/cache/uv"])

    def test_paths_already_under_the_root_are_kept(self):
        values = make_values(
            ZEO_ROOT="/managed",
            TMPDIR="/managed/jobs/one/tmp",
            UV_CACHE_DIR="/managed/jobs/one/uv",
        )
        self.assertEqual(values, ["/managed/jobs/one/tmp", "/managed/jobs/one/uv"])

    def test_trailing_slash_on_the_root_is_ignored(self):
        values = make_values(ZEO_ROOT="/managed/", TMPDIR="/managed/jobs/one")
        self.assertEqual(values, ["/managed/jobs/one", "/managed/cache/uv"])

    def test_relative_root_is_refused(self):
        with self.assertRaises(subprocess.CalledProcessError):
            make_values(ZEO_ROOT="relative")

    def test_unmanaged_host_is_unchanged(self):
        values = make_values(TMPDIR="/elsewhere")
        self.assertEqual(values, ["/elsewhere", ""])
