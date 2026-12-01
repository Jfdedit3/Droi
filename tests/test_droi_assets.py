#!/usr/bin/env python3
"""Assert every shipped guest script is registered for existing-root staging."""
import re
import sys
import zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
workflow = (ROOT / ".github/workflows/build-apk.yml").read_text()
patch = (ROOT / "patches/android.patch").read_text()
match = re.search(r"for script in (droi-apps[^;]+); do", workflow)
assert match, "Missing guest script packaging loop"
scripts = match.group(1).split()
assert len(scripts) == len(set(scripts))
for script in scripts:
    assert (ROOT / "linux" / script).is_file(), script
    assert f'"usr/bin/{script}" to "usr/bin/{script}"' in patch, f"{script} not staged"
assert "droi-update" in scripts and "droi-notify" in scripts and "droi-game-downloader" in scripts
dpkg_wrapper = ROOT / "linux" / "dpkg"
assert dpkg_wrapper.is_file()
assert '"usr/local/bin/dpkg" to "usr/local/bin/dpkg"' in patch
assert "install -Dm755 .droi/linux/dpkg tools/linuxfs/overlay/usr/local/bin/dpkg" in workflow
assert "install -Dm755 .droi/linux/dpkg app/src/main/assets/linuxfs/usr/local/bin/dpkg" in workflow
assert "/usr/local/bin/droiddeck-root" in dpkg_wrapper.read_text()
assert 'exec /usr/bin/dpkg "$@"' in dpkg_wrapper.read_text()
if len(sys.argv) > 1:
    with zipfile.ZipFile(sys.argv[1]) as apk:
        for script in scripts:
            asset = f"assets/linuxfs/usr/bin/{script}"
            assert apk.read(asset) == (ROOT / "linux" / script).read_bytes(), f"APK script mismatch: {asset}"
        assert apk.read("assets/linuxfs/usr/local/bin/dpkg") == dpkg_wrapper.read_bytes()

import tempfile, os, stat, zipfile as zf, shutil, subprocess
def _simulate_asset_staging():
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "app/src/main/assets/linuxfs/usr/local/bin/dpkg"
        dest.parent.mkdir(parents=True)
        subprocess.check_call(["install", "-Dm755", str(dpkg_wrapper), str(dest)])
        assert dest.is_file()
        assert dest.read_bytes() == dpkg_wrapper.read_bytes()
        assert dest.stat().st_mode & 0o111
        fake = Path(tmp) / "fake.apk"
        with zf.ZipFile(fake, "w") as package:
            for script in scripts:
                package.writestr(f"assets/linuxfs/usr/bin/{script}", (ROOT / "linux" / script).read_bytes())
            package.write(dest, "assets/linuxfs/usr/local/bin/dpkg")
        with zf.ZipFile(fake) as package:
            assert package.read("assets/linuxfs/usr/local/bin/dpkg") == dpkg_wrapper.read_bytes()
_simulate_asset_staging()
print("Droi guest script packaging and staging checks passed")
