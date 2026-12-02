import hashlib
import tempfile
import unittest
from pathlib import Path
from scripts.ota_device import install, validate, version_tuple

DATA = b"firmware-testing-bytes-0123456789"
SHA = hashlib.sha256(DATA).hexdigest()
MANIFEST = {"version": "v1.2.0", "target": "STM32F103C8", "size": len(DATA), "sha256": SHA}

class OTATests(unittest.TestCase):
    def test_valid_update(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "firmware.bin"
            self.assertEqual(install(MANIFEST, DATA, "v1.1.0", dest), "v1.2.0")
            self.assertEqual(dest.read_bytes(), DATA)
    def test_tampered_firmware_rejected(self):
        with self.assertRaisesRegex(ValueError, "SHA256"):
            validate(MANIFEST, DATA + b"bad", "v1.1.0") if False else validate(MANIFEST, b"wrong-data-shape-not-same", "v1.1.0")
    def test_equal_or_old_version_rejected(self):
        with self.assertRaisesRegex(ValueError, "Rollback"):
            validate(MANIFEST, DATA, "v1.2.0")
    def test_wrong_hardware_rejected(self):
        with self.assertRaisesRegex(ValueError, "Wrong target"):
            validate({**MANIFEST, "target": "ESP32"}, DATA, "v1.1.0")
    def test_version_order(self):
        self.assertTrue(version_tuple("v1.10.0") > version_tuple("v1.9.9"))

if __name__ == "__main__":
    unittest.main()
