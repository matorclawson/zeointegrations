"""Check where provider fallbacks place scratch files."""

import os
import tempfile
import unittest
from unittest import mock

from zeo_integrations._scratch import scratch_dir


class ScratchDirTests(unittest.TestCase):
    def test_managed_root_selects_its_tmp_folder(self):
        root = os.path.abspath("managed-root")
        with mock.patch.dict(os.environ, {"ZEO_ROOT": root}):
            self.assertEqual(scratch_dir(), os.path.join(root, "tmp"))
        self.assertFalse(os.path.exists(root))

    def test_unset_or_empty_root_keeps_the_platform_default(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("ZEO_ROOT", None)
            self.assertEqual(scratch_dir(), tempfile.gettempdir())
            os.environ["ZEO_ROOT"] = ""
            self.assertEqual(scratch_dir(), tempfile.gettempdir())

    def test_relative_root_is_refused(self):
        with mock.patch.dict(os.environ, {"ZEO_ROOT": "relative"}):
            with self.assertRaises(ValueError):
                scratch_dir()
