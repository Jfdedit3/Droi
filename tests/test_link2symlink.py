#!/usr/bin/env python3
"""The desktop PRoot session must emulate hard links without fake-root or losing the fast path."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
patch = (root / "patches" / "android.patch").read_text()
workflow = (root / ".github" / "workflows" / "build-apk.yml").read_text()
changelog = (root / "CHANGELOG.md").read_text()

java = "app/src/main/java/com/droiddeck/launcher/runtime/LinuxRuntime.java"
assert f"diff --git a/{java} b/{java}" in patch
assert 'return prootPrefix(context, root, cwd, true);' in patch
assert 'cmd.add("--link2symlink");' in patch
assert "link/linkat already leave the" in patch
assert "does not disable ProotFastPath" in patch
assert "userCommandsKeepTheAppUidAndEmulateHardLinks" in patch

added = "\n".join(
    line[1:] for line in patch.splitlines()
    if line.startswith("+") and not line.startswith("+++")
)
removed = "\n".join(
    line[1:] for line in patch.splitlines()
    if line.startswith("-") and not line.startswith("---")
)
assert 'cmd.add("--link2symlink")' in added
assert 'assertTrue("--link2symlink" in cmd)' in added
assert 'assertFalse("--link2symlink" in cmd)' in removed
# The desktop/user path must not gain fake-root; -0 stays only on the existing privileged prefix.
assert 'cmd.add("-0")' not in added
assert "python3 tests/test_link2symlink.py" in workflow
assert "`--link2symlink`" in changelog
print("Desktop PRoot --link2symlink patch checks passed")
