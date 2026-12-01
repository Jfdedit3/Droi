#!/usr/bin/env python3
from importlib.machinery import SourceFileLoader
from pathlib import Path
m=SourceFileLoader("updater",str(Path(__file__).resolve().parents[1]/"linux/droi-update")).load_module()
assert m.version_number("droi-1065")==1065
assert m.version_number("invalid")==0
for root in ([],["/usr/local/bin/droiddeck-root"]):
    steps=m.commands(root)
    assert len(steps)==3
    assert all(command[:len(root)]==root for _,command in steps)
    assert "--no-remove" in steps[1][1]
    assert "--with-new-pkgs" in steps[1][1]
    assert all("autoremove" not in command and "dist-upgrade" not in command for _,command in steps)
print("Droi Update command and version tests passed")

import os, tempfile, subprocess
from unittest import mock

def test_locks_and_retry():
    with tempfile.TemporaryDirectory() as tmp:
        proc = Path(tmp)/"proc"
        idle = proc/"1"
        idle.mkdir(parents=True)
        (idle/"comm").write_text("bash\n")
        held_proc = proc/"42"
        # idle first
        m.PROC_DIR = proc
        lock = Path(tmp)/"dpkg.lock"
        lock.write_text("x")
        assert m.apt_process_running() is False
        removed = m.clear_stale_apt_locks([], emit=lambda *_: None, proc_dir=proc, locks=[str(lock)])
        assert removed is True
        assert not lock.exists()
        held_proc.mkdir()
        (held_proc/"comm").write_text("dpkg\n")
        lock.write_text("x")
        assert m.apt_process_running() is True
        kept = m.clear_stale_apt_locks([], emit=lambda *_: None, proc_dir=proc, locks=[str(lock)])
        assert kept is False
        assert lock.exists()

    calls = []
    def fake_run(argv, env, emit):
        calls.append(list(argv))
        # Fail the first apt-get upgrade, succeed after repair
        if argv[-1] == "upgrade":
            failed = any(c[-1] == "upgrade" for c in calls[:-1])
            emit("fail\n" if not failed else "ok\n")
            return 0 if failed else 1
        emit("repair\n")
        return 0
    env = {"DEBIAN_FRONTEND": "noninteractive"}
    lines = []
    with mock.patch.object(m, "_run_logged", side_effect=fake_run),          mock.patch.object(m, "clear_stale_apt_locks", return_value=True):
        code = m.run_apt_step(["apt-get", "-y", "upgrade"], env, lines.append, [])
    assert code == 0
    assert any("réparation puis nouvel essai" in line for line in lines)
    assert [c[-1] for c in calls].count("upgrade") == 2
    assert ["dpkg", "--configure", "-a"] in calls
    assert any(c[-2:] == ["-f", "install"] or "-f" in c for c in calls)

test_locks_and_retry()
print("Droi Update APT repair tests passed")
