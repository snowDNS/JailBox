import contextlib
import io
import os
import plistlib
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from inspect_nyxian_rom import inspect


def make_rom(path, *, unsafe=False, missing_executable=False):
    top = "TestROM"
    manifest = {
        "NXRomManifestVersion": 1,
        "NXRomIdentifier": "org.example.jailbox.test",
        "NXRomName": "JailBox Test ROM",
        "NXRomVersion": "0.0.1",
        "NXRomMinimumNyxianVersion": "0.12.0",
        "NXRomExecutable": "bin/rom-init",
        "NXRomSecurityVersion": 1,
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(top + "/manifest.plist", plistlib.dumps(manifest))
        if not missing_executable:
            archive.writestr(top + "/bin/rom-init", b"test-only placeholder")
        if unsafe:
            archive.writestr(top + "/../escape.txt", b"outside")


class InspectorTests(unittest.TestCase):
    def run_inspector(self, path):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = inspect(path)
        return result, output.getvalue()

    def test_structurally_valid_test_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "test.zip")
            make_rom(path)
            result, output = self.run_inspector(path)
            self.assertEqual(result, 0)
            self.assertIn("ZIP layout: valid", output)
            self.assertIn("NXRomFiles.plist: missing", output)
            self.assertIn("does NOT verify ECDSA signatures", output)

    def test_rejects_missing_executable(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "test.zip")
            make_rom(path, missing_executable=True)
            result, output = self.run_inspector(path)
            self.assertEqual(result, 1)
            self.assertIn("NXRomExecutable is not present", output)

    def test_rejects_unsafe_path(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "test.zip")
            make_rom(path, unsafe=True)
            result, output = self.run_inspector(path)
            self.assertEqual(result, 1)
            self.assertIn("unsafe archive path", output)


if __name__ == "__main__":
    unittest.main()
