"""Create versioned OTA manifest and validate compiled STM32 firmware."""
import hashlib
import json
import os
import struct
from datetime import datetime, timezone
from pathlib import Path

version = os.environ["OTA_VERSION"]
run_sha = os.environ["GITHUB_SHA"]
repo = os.environ.get("GITHUB_REPOSITORY", "aregdz/17labcicd")
asset = "firmware.bin"
path = Path("dist")
path.mkdir(exist_ok=True)
binary = Path("build/firmware.bin").read_bytes()
assert 200 <= len(binary) <= 64 * 1024, "Firmware invalid for 64-KiB flash"
initial_sp, reset_handler = struct.unpack_from("<II", binary, 0)
assert initial_sp == 0x20005000, "Invalid STM32 stack pointer"
assert 0x08000000 <= (reset_handler & ~1) < 0x08010000 and reset_handler & 1, "Invalid reset vector"
(path / asset).write_bytes(binary)
sha = hashlib.sha256(binary).hexdigest()
url = f"https://github.com/{repo}/releases/download/{version}/{asset}"
manifest = {
    "version": version,
    "target": "STM32F103C8",
    "file": asset,
    "firmware_url": url,
    "sha256": sha,
    "size": len(binary),
    "commit": run_sha,
    "built_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "algorithm": "SHA256"
}
(path / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
(path / "SHA256SUMS").write_text(f"{sha}  {asset}\n", encoding="utf-8")
print("OTA MANIFEST CREATED:", json.dumps(manifest, ensure_ascii=False))
print(f"FIRMWARE BUILD PASS: {len(binary)} bytes; SHA256={sha}")
print("VECTOR TABLE PASS: initial SP and reset handler valid")
