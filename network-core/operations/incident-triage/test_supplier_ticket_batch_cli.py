"""AI-assisted synthetic regression tests."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from supplier_ticket_batch_cli import main

class CliTests(unittest.TestCase):
    def invoke(self, payload):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "snapshot.json"
            path.write_text(payload, encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                status = main([str(path)])
            return status, out.getvalue(), err.getvalue()

    def test_invalid_json(self):
        status, out, err = self.invoke("{")
        self.assertEqual(status, 2)
        self.assertEqual(out, "")
        self.assertIn("Invalid evidence", err)

    def test_wrong_shape(self):
        self.assertEqual(self.invoke("null")[0], 2)

    def test_fixture(self):
        fixture = Path(__file__).with_name("supplier_ticket_batch.json")
        status, out, err = self.invoke(fixture.read_text(encoding="utf-8"))
        self.assertEqual(status, 0, err)
        self.assertIs(json.loads(out)["human_review_required"], True)

if __name__ == "__main__":
    unittest.main()
