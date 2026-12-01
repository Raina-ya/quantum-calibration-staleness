import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class FreezeCliTests(unittest.TestCase):
    def test_invalid_record_returns_nonzero(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "invalid-freeze.json"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "make_freeze_record.py"),
                    "--grant",
                    "backcast_blind",
                    "--output",
                    str(output),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(0, completed.returncode)
            self.assertIn("NOT valid yet", completed.stdout)


if __name__ == "__main__":
    unittest.main()
