"""Check that the standalone installer ships exactly the files in this checkout."""
import base64
import hashlib
from io import BytesIO
from pathlib import Path
import re
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]


class InstallerTests(unittest.TestCase):
    def test_installer_payload_matches_checkout(self):
        script = (ROOT / "Install-QuickMarks-v2.ps1").read_text(encoding="utf-8-sig")
        self.assertIn("Join-Path $env:APPDATA", script)
        encoded = script.split("$archiveData = @(", 1)[1].split(") -join", 1)[0]
        parts = re.findall(r"'([^']+)'", encoded)
        data = base64.b64decode("".join(parts), validate=True)
        self.assertIn("$archiveHash = '{}'".format(hashlib.sha256(data).hexdigest()), script)
        files = [ROOT / "QuickStart.html"]
        files.extend(path for path in (ROOT / "QuickMarks.extension").rglob("*")
                     if path.is_file() and path.suffix in {".py", ".xaml", ".yaml", ".png"})
        with zipfile.ZipFile(BytesIO(data)) as package:
            self.assertCountEqual(package.namelist(), [p.relative_to(ROOT).as_posix() for p in files])
            for file in files:
                relative = file.relative_to(ROOT).as_posix()
                payload = package.read(relative)
                self.assertEqual(payload, file.read_bytes(), relative)
                self.assertIn(hashlib.sha256(payload).hexdigest(), script)
