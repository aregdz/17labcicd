"""Simulated OTA client: version gate, SHA256 verification and atomic write.

The SHA256 digest detects damage but DOES NOT authenticate a publisher.
For production OTA use authenticated signed metadata, TLS, secure boot, etc.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
from urllib.request import urlopen


def version_tuple(text):
    if not text.startswith("v"):
        raise ValueError("OTA version should begin with v")
    return tuple(int(part) for part in text[1:].split("."))


def validate(manifest, binary, current):
    if manifest["target"] != "STM32F103C8":
        raise ValueError("Wrong target hardware")
    if version_tuple(manifest["version"]) <= version_tuple(current):
        raise ValueError("Rollback/old version rejected")
    if len(binary) != manifest["size"]:
        raise ValueError("Firmware size mismatch")
    if hashlib.sha256(binary).hexdigest() != manifest["sha256"]:
        raise ValueError("SHA256 mismatch (corrupt firmware)")
    return manifest["version"]


def install(manifest, binary, current, destination):
    version = validate(manifest, binary, current)
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    stage = destination.with_suffix(".pending")
    stage.write_bytes(binary)
    os.replace(stage, destination)
    print(f"OTA DEVICE INSTALL PASS: {current} -> {version}; {len(binary)} bytes")
    return version


def download(url):
    with urlopen(url, timeout=30) as reply:
        return reply.read()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, help="Local manifest.json or HTTPS URL")
    parser.add_argument("--firmware", help="Local file, else fetch the URL in manifest")
    parser.add_argument("--current", default="v0.0.0")
    parser.add_argument("--destination", default="/tmp/stm32-installed.bin")
    args = parser.parse_args()
    if args.manifest.startswith("https://"):
        manifest = json.loads(download(args.manifest))
    else:
        manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    data = Path(args.firmware).read_bytes() if args.firmware else download(manifest["firmware_url"])
    install(manifest, data, args.current, args.destination)
    print("OTA VERIFY PASS: SHA256, target, version and atomic write")


if __name__ == "__main__":
    main()
