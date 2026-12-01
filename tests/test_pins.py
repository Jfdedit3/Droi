#!/usr/bin/env python3
"""Assert download pins use the measured SHA-256 values and are checked before use."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPENCODE_SHA = "b60226508704fc97d7b9d12ae6d4a6f819dfe02b22c190a0425c14ef632b056b"
DEPOT_SHA = "d9fb612ccebc1db8eeea3b4045d2221ec70431381393ce908fb72f01d4f9c812"
apps = (ROOT / "linux/droi-apps").read_text()
downloader = (ROOT / "linux/droi-game-downloader").read_text()
readme = (ROOT / "README.md").read_text()
assert f"OPENCODE_INSTALL_SHA256={OPENCODE_SHA}" in apps
assert "sha256sum -c" in apps
assert apps.index('sha256sum -c') < apps.index('bash "$temp/install.sh"')
assert f'SHA256="{DEPOT_SHA}"' in downloader
assert "hashlib.sha256" in downloader
assert downloader.index("digest!=SHA256") < downloader.index("ZipFile(archive)")
assert OPENCODE_SHA in readme and DEPOT_SHA in readme
assert "curl -fsSL https://opencode.ai/v2/install | bash" not in readme
assert "curl -fsSL" not in readme or "| bash" not in readme
print("Download pin and verification checks passed")
