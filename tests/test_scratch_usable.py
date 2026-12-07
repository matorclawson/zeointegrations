"""Check the doctor's rule for a usable temporary directory."""

import tempfile
import unittest
from pathlib import Path

from tools.repo_maintenance import scratch_usable


class ScratchUsableTests(unittest.TestCase):
    def test_managed_root_and_checkout_boundaries(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory).resolve()
            checkout, root = base / "checkout", base / "managed"
            inside, outside = root / "tmp", base / "other"
            for path in (checkout, inside, outside):
                path.mkdir(parents=True)
            self.assertTrue(scratch_usable(outside, checkout, ""))
            self.assertTrue(scratch_usable(inside, checkout, str(root)))
            self.assertFalse(scratch_usable(outside, checkout, str(root)))
            self.assertFalse(scratch_usable(checkout, checkout, ""))
            self.assertFalse(scratch_usable(base / "missing", checkout, ""))
