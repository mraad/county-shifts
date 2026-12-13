import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from panel import load_panel


class PanelTests(unittest.TestCase):
    def test_revision_before_scoring_invalidates_panel(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "rates.csv"
            path = Path(folder) / "panel.npz"
            source.write_text("place,2014-12,2015-01\n18053,4,5\n")
            np.savez(path, source_sha256=sha256(source.read_bytes()).hexdigest(), rate=[[5]])
            with load_panel(path, source) as panel:
                self.assertEqual(panel["rate"].item(), 5)
            source.write_text("place,2014-12,2015-01\n18053,6,5\n")
            with self.assertRaisesRegex(ValueError, "uv run panel.py"), load_panel(path, source):
                pass

    def test_legacy_panel_requires_rebuild(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "panel.npz"
            np.savez(path, rate=[[5]])
            with self.assertRaisesRegex(ValueError, "uv run panel.py"), load_panel(path):
                pass
