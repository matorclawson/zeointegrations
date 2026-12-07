"""Where provider fallbacks put scratch files. Importing creates nothing."""

import os
import tempfile


def scratch_dir() -> str:
    """Return ``$ZEO_ROOT/tmp`` when set, else the platform temporary directory."""
    root = os.environ.get("ZEO_ROOT")
    if not root:
        return tempfile.gettempdir()
    if not os.path.isabs(root):
        raise ValueError("ZEO_ROOT must be an absolute path")
    return os.path.join(root, "tmp")
