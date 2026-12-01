#!/usr/bin/env python3
from pathlib import Path
root=Path(__file__).resolve().parents[1]
apps=(root/"linux/droi-apps").read_text()
session=(root/"linux/droi-shell-session").read_text()
update=(root/"linux/droi-update").read_text()
assert all(f"== SETUP {i}/5" in apps for i in range(1,6))
assert apps.index('apt-get -o DPkg::Lock::Timeout=600 -o Acquire::Retries=3') < apps.index('== SETUP 4/5')
assert apps.index('if [ "$app_result" != 0 ] || ! defaults_needed') < apps.index('mv -f "$setup_marker.tmp" "$setup_marker"')
assert session.index("droi-update --first-run") < session.rindex("/usr/bin/droi-shell")
assert '"setup"],stdout=subprocess.PIPE' in update
assert "--no-remove" in apps and "--with-new-pkgs" in apps
print("First setup integration checks passed")

assert apps.index('mv -f "$system_marker.tmp" "$system_marker"') < apps.index("== SETUP 4/5")
assert "timeout=30" in apps
assert "https://opencode.ai/v2/install" in apps
assert "OPENCODE_INSTALL_SHA256=b60226508704fc97d7b9d12ae6d4a6f819dfe02b22c190a0425c14ef632b056b" in apps
assert "sha256sum -c" in apps
assert 'curl' in apps and "| bash" not in apps
assert "--no-modify-path" in apps
assert "npm install" not in apps
assert "npm" not in update[update.index("def installed_opencode"):update.index("def release_status")]
assert apps.index("PYVERIFY\n        )") < apps.index('mv -Tf "$stage" "$bin/opencode"')
assert ".droi-v2-version" in apps
assert "exit 3" in apps
assert "[droi-setup]" in update
assert "droiddeck-pipewire start" in session

assert "openbox metacity xwayland" in apps
assert "metacity --replace" in session
assert "focus-mode click" in session
assert "start_wm openbox" in session

assert 'if [ "${1:-}" = --prepare ]; then exit 0; fi' in session
assert 'if [ "${1:-}" = --recovery ]; then' in session
assert "droi-opencode.desktop" in apps

assert "dpkg --configure -a" in apps
assert " -y -f install" in apps or " -f install -y" in apps or "-y -f install" in apps
assert "repair_apt" in apps and "apt_retry" in apps
assert 'export DEBIAN_FRONTEND=noninteractive' in apps
assert "apt_process_running" in apps
assert "/var/lib/dpkg/lock-frontend" in apps
assert apps.index("repair_apt") < apps.index("== SETUP 1/5")
assert apps.index('apt_retry "${apt_cmd[@]}"') < apps.index("== SETUP 2/5")
assert "Échec d'APT ; réparation puis nouvel essai." in apps

import os, stat, subprocess, tempfile

def _snippet():
    start = apps.index("# BEGIN APT_REPAIR")
    end = apps.index("# END APT_REPAIR") + len("# END APT_REPAIR")
    return apps[start:end]

def _run_repair(script, env, cwd=None):
    completed = subprocess.run(["bash", "-eu", "-o", "pipefail", "-c", script],
                               env=env, cwd=cwd, text=True, capture_output=True)
    return completed

def test_locks_cleared_when_idle():
    with tempfile.TemporaryDirectory() as tmp:
        proc = Path(tmp) / "proc" / "1"
        proc.mkdir(parents=True)
        (proc / "comm").write_text("bash\n")
        lock_dir = Path(tmp) / "locks"
        lock_dir.mkdir()
        idle_lock = lock_dir / "lock"
        frontend = lock_dir / "lock-frontend"
        idle_lock.write_text("")
        frontend.write_text("")
        env = os.environ.copy()
        env["DROI_PROC_DIR"] = str(Path(tmp) / "proc")
        env["DROI_APT_LOCKS"] = f"{idle_lock}:{frontend}"
        script = "root_cmd=()\n" + _snippet() + "\nclear_stale_apt_locks\n"
        result = _run_repair(script, env)
        assert result.returncode == 0, result.stderr + result.stdout
        assert "verrous APT/dpkg orphelins" in result.stdout
        assert not idle_lock.exists()
        assert not frontend.exists()

def test_locks_kept_when_dpkg_running():
    with tempfile.TemporaryDirectory() as tmp:
        proc = Path(tmp) / "proc" / "42"
        proc.mkdir(parents=True)
        (proc / "comm").write_text("dpkg\n")
        lock_dir = Path(tmp) / "locks"
        lock_dir.mkdir()
        held = lock_dir / "lock"
        held.write_text("held")
        env = os.environ.copy()
        env["DROI_PROC_DIR"] = str(Path(tmp) / "proc")
        env["DROI_APT_LOCKS"] = str(held)
        script = "root_cmd=()\n" + _snippet() + "\nclear_stale_apt_locks\n"
        result = _run_repair(script, env)
        assert result.returncode == 0, result.stderr + result.stdout
        assert "verrous sont conservés" in result.stdout
        assert held.exists()
        assert held.read_text() == "held"

def test_apt_retry_once_after_repair():
    with tempfile.TemporaryDirectory() as tmp:
        bin_dir = Path(tmp) / "bin"
        bin_dir.mkdir()
        state = Path(tmp) / "state"
        apt = bin_dir / "apt-get"
        dpkg = bin_dir / "dpkg"
        apt.write_text("""#!/bin/bash
set -eu
state_dir="${DROI_TEST_STATE:?}"
if printf '%s\\n' "$@" | grep -qx -- -f; then
  echo "repair-install" >> "$state_dir/log"
  exit 0
fi
count_file="$state_dir/fail"
if [ ! -f "$count_file" ]; then
  echo 1 > "$count_file"
  echo "E: dpkg was interrupted, you must manually run 'dpkg --configure -a'" >&2
  exit 1
fi
echo "install-ok" >> "$state_dir/log"
exit 0
""")
        dpkg.write_text("""#!/bin/bash
set -eu
echo "dpkg $*" >> "${DROI_TEST_STATE:?}/log"
exit 0
""")
        apt.chmod(0o755)
        dpkg.chmod(0o755)
        proc = Path(tmp) / "proc" / "1"
        proc.mkdir(parents=True)
        (proc / "comm").write_text("bash\n")
        env = os.environ.copy()
        env["PATH"] = str(bin_dir) + os.pathsep + env.get("PATH", "")
        env["DROI_PROC_DIR"] = str(Path(tmp) / "proc")
        env["DROI_APT_LOCKS"] = str(Path(tmp) / "missing.lock")
        env["DROI_TEST_STATE"] = str(state)
        state.mkdir()
        script = "root_cmd=()\n" + _snippet() + "\napt_retry apt-get -y install ca-certificates\n"
        result = _run_repair(script, env)
        assert result.returncode == 0, result.stderr + result.stdout
        log = (state / "log").read_text()
        assert "dpkg --configure -a" in log
        assert "repair-install" in log
        assert "install-ok" in log
        assert "Échec d'APT ; réparation puis nouvel essai." in result.stdout

test_locks_cleared_when_idle()
test_locks_kept_when_dpkg_running()
test_apt_retry_once_after_repair()
print("APT self-heal checks passed")


def test_dpkg_wrapper_uses_droiddeck_root():
    wrapper = root / "linux" / "dpkg"
    assert wrapper.is_file()
    body = wrapper.read_text()
    assert "droiddeck-root" in body
    assert "/usr/bin/dpkg" in body
    with tempfile.TemporaryDirectory() as tmp:
        bin_dir = Path(tmp) / "bin"
        bin_dir.mkdir()
        helper = bin_dir / "droiddeck-root"
        real = bin_dir / "real-dpkg"
        # Rewrite wrapper to use test helper/real paths via a tiny shim
        shim = Path(tmp) / "dpkg"
        shim.write_text(body.replace("/usr/local/bin/droiddeck-root", str(helper)).replace("/usr/bin/dpkg", str(real)))
        shim.chmod(0o755)
        helper.write_text("""#!/bin/bash
echo "helper $@" > "${DROI_TEST_STATE}/log"
exit 0
""")
        real.write_text("""#!/bin/bash
echo "real $@" > "${DROI_TEST_STATE}/log"
exit 0
""")
        helper.chmod(0o755)
        real.chmod(0o755)
        id_stub = bin_dir / "id"
        id_stub.write_text("#!/bin/bash\n[ \"$1\" = -u ] && echo 10123 && exit 0\nexec /usr/bin/id \"$@\"\n")
        id_stub.chmod(0o755)
        state = Path(tmp) / "state"
        state.mkdir()
        env = os.environ.copy()
        env["PATH"] = str(bin_dir) + os.pathsep + env.get("PATH", "")
        env["DROI_TEST_STATE"] = str(state)
        result = subprocess.run([str(shim), "--configure", "-a"], env=env, text=True, capture_output=True)
        assert result.returncode == 0, result.stderr
        log = (state / "log").read_text().strip()
        assert log.startswith("helper ")
        assert "--configure -a" in log
        assert str(real) in log

test_dpkg_wrapper_uses_droiddeck_root()
print("dpkg wrapper checks passed")
