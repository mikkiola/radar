"""Real Git hook-dispatch tests for the .tooltempest.lock integrity guard (ADR-0025)
for the DocOps checker the same hooks run (ADR-0026) and for the ToolTempest pin
check that is their first step (ADR-0031), for the evidence gate of pre-push
(ToolTempest ADR-0024), for the ADR citation check that runs before the evidence
gate (ADR-0034) and for the secret scan that is the last step of pre-push
(ADR-0032).

Every test builds disposable repositories under tmp_path: a fixture "upstream"
(the source of the vendored file), a bare "remote", and a project that carries
the real checker, hook sources and installer copied from this repository. The
hooks are installed with the real installer and exercised through Git itself
(git commit, git push, git hook run); a hook file is called directly only to read
its own exit code (test_p4).
The DocOps checker (STUB_DOCOPS), the pin check (STUB_PIN), the evidence tool
(STUB_EVIDENCE), the ADR citation check (STUB_ADR) and the secret scanner (STUB_SCANNER, a `betterleaks` on the lab's
PATH) are stubs: the real ones are untracked or not installed in CI, and these
tests pin what the hooks do with their arguments, their stdin, their exit codes
and, for the evidence tool, its verdict line, not what they decide. Only the tests
that use the `real_scanner` fixture run the installed Betterleaks, and only the
tests that use the `real_evidence` fixture run the materialized evidence tool; both
groups skip without it.

Nothing here touches this repository's .git/hooks, the real lock, the real
vendored file, or the network: the lock's `repository` is file:///nonexistent
and the only remote is a local bare repository. Commits that must carry a state
the hooks would refuse (to prove the push-side check) are built with
core.hooksPath pointed at /dev/null, never with --no-verify.

The "materialize" and "verify-upstream" blocks are extracted from the ADR, so
what is tested is exactly what is documented.
"""
import hashlib
import json
import os
import re
import random
import shutil
import string
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
ADR = REPO / "docs" / "adr" / "0025-tooltempest-lock-integrity-guard.md"
LOCK = ".tooltempest.lock"
REL = "scripts/pinned_fixture.py"
VENDORED = b"# fixture vendored file\nprint('vendored')\n"
VENDORED_SHA = hashlib.sha256(VENDORED).hexdigest()
OTHER = b"# another version of the vendored file\n"
OTHER_SHA = hashlib.sha256(OTHER).hexdigest()
EMPTY_INPUT_SHA = hashlib.sha256(b"").hexdigest()
BAD_SHA = "0" * 64
DOCOPS_REL = "scripts/docops.py"
PIN_REL = "scripts/tt_pin_check.py"
EVIDENCE_REL = "scripts/evidence.py"
ADR_REL = "scripts/check-adr-citation.sh"
EVIDENCE_LIST = ".evidence-checks"
# What the "checker not found" block message must tell the user to run and read.
MATERIALIZE_HINT = ("tooling.py materialize", "--root", "--source", "--apply", "consumer-contract.md")
# Records its argv and (for --push-stdin) its stdin as one JSON line, then exits with STUB_DOCOPS_EXIT.
STUB_DOCOPS = """\
import json, os, sys
data = sys.stdin.buffer.read().decode() if "--push-stdin" in sys.argv else None
with open(os.environ["STUB_DOCOPS_LOG"], "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"argv": sys.argv[1:], "stdin": data}) + "\\n")
sys.exit(int(os.environ.get("STUB_DOCOPS_EXIT", "0")))
"""
# Records its argv and (for `push`) its stdin as one JSON line, then exits with STUB_PIN_EXIT.
STUB_PIN = """\
import json, os, sys
data = sys.stdin.buffer.read().decode() if sys.argv[1:2] == ["push"] else None
with open(os.environ["STUB_PIN_LOG"], "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"argv": sys.argv[1:], "stdin": data}) + "\\n")
sys.exit(int(os.environ.get("STUB_PIN_EXIT", "0")))
"""
# Appends a CALL line and its stdin to STUB_ADR_LOG, then exits with STUB_ADR_EXIT. It stands in for the
# ADR citation check that the pin delivers (ToolTempest ADR-0026); the tests that use the `real_adr_check`
# fixture run the installed script instead.
STUB_ADR = """\
#!/usr/bin/env bash
{ printf 'CALL\\n'; cat; } >> "$STUB_ADR_LOG"
exit "${STUB_ADR_EXIT:-0}"
"""
# Records its argv and (for --push-stdin) its stdin as one JSON line, prints STUB_EVIDENCE_OUTPUT
# (by default the PASS line of the mode it was called in), then exits with STUB_EVIDENCE_EXIT. A ref
# line that holds STUB_EVIDENCE_REFUSE_REF is refused, whatever the other variables say.
STUB_EVIDENCE = """\
import json, os, sys
data = sys.stdin.read() if "--push-stdin" in sys.argv else None
with open(os.environ["STUB_EVIDENCE_LOG"], "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"argv": sys.argv[1:], "stdin": data}) + "\\n")
refuse = os.environ.get("STUB_EVIDENCE_REFUSE_REF")
if refuse and refuse in (data or ""):
    print("PUSH REFUSE refs=1 evaluated=1 skipped=0")
    sys.exit(1)
default = "GATE PASS commit=- tree=-" if data is None else "PUSH PASS refs=1 evaluated=1 skipped=0"
print(os.environ.get("STUB_EVIDENCE_OUTPUT", default))
sys.exit(int(os.environ.get("STUB_EVIDENCE_EXIT", "0")))
"""


def text(result):
    return result.stdout + result.stderr


def ok(result):
    assert result.returncode == 0, text(result)
    return result


def blocked(result):
    assert result.returncode != 0, text(result)
    return result


def adr_block(name):
    match = re.search(r"```sh " + re.escape(name) + r"\n(.*?)\n```", ADR.read_text(encoding="utf-8"), re.S)
    assert match, f"ADR-0025 has no '```sh {name}' block"
    return match.group(1)


# Records its argv, its working directory and the scanner configuration variables it
# inherited as one JSON line, prints STUB_SCAN_REPORT, then exits with STUB_SCAN_EXIT.
STUB_SCANNER = """\
#!/usr/bin/env python3
import json, os, sys
with open(os.environ["STUB_SCAN_LOG"], "a", encoding="utf-8") as handle:
    config = {k: v for k, v in os.environ.items() if k.startswith(("BETTERLEAKS_", "GITLEAKS_"))}
    handle.write(json.dumps({"argv": sys.argv[1:], "cwd": os.getcwd(), "config": config}) + "\\n")
sys.stdout.write(os.environ.get("STUB_SCAN_REPORT", ""))
sys.exit(int(os.environ.get("STUB_SCAN_EXIT", "0")))
"""
SCAN_REL = "cfg.txt"


class Lab:
    def __init__(self, base):
        self.base = Path(base)
        self.home = self.base / "home"
        self.tmp = self.base / "tmp"
        self.bin = self.base / "bin"
        self.home.mkdir()
        self.tmp.mkdir()
        self.bin.mkdir()
        scanner = self.bin / "betterleaks"
        scanner.write_text(STUB_SCANNER, encoding="utf-8")
        scanner.chmod(0o755)
        self.env = {
            "PATH": f"{self.bin}{os.pathsep}{os.environ.get('PATH', '/usr/bin:/bin')}",
            "HOME": str(self.home),
            "TMPDIR": str(self.tmp),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
            "PYTHONDONTWRITEBYTECODE": "1",
            "LC_ALL": "C",
            "STUB_DOCOPS_LOG": str(self.base / "docops.log"),
            "STUB_PIN_LOG": str(self.base / "pin.log"),
            "STUB_SCAN_LOG": str(self.base / "scan.log"),
            "STUB_EVIDENCE_LOG": str(self.base / "evidence.log"),
            "STUB_ADR_LOG": str(self.base / "adr.log"),
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@t",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@t",
        }
        self.tt = self.base / "tt"
        self.remote = self.base / "remote.git"
        self.proj = self.base / "proj"
        self.clones = 0
        self._build()

    # -- process helpers -----------------------------------------------------
    def run(self, argv, cwd, extra=None, data=None):
        env = dict(self.env)
        env.update(extra or {})
        kwargs = {"input": data} if data is not None else {"stdin": subprocess.DEVNULL}
        return subprocess.run(
            argv, cwd=str(cwd), env=env, capture_output=True, text=True, **kwargs,
        )

    def git(self, cwd, *args, extra=None, check=True, data=None):
        result = self.run(["git", *args], cwd, extra, data)
        if check:
            assert result.returncode == 0, f"git {' '.join(args)} failed:\n{text(result)}"
        return result

    # -- fixture construction ------------------------------------------------
    def lock_text(self, **overrides):
        data = {
            "repository": "file:///nonexistent",
            "commit": self.commit,
            "path": REL,
            "sha256": VENDORED_SHA,
        }
        data.update(overrides)
        return json.dumps(data, indent=2) + "\n"

    def _build(self):
        self.tt.mkdir()
        self.git(self.tt, "init", "-q", "-b", "main")
        (self.tt / "scripts").mkdir()
        (self.tt / REL).write_bytes(VENDORED)
        self.git(self.tt, "add", REL)
        self.git(self.tt, "commit", "-q", "-m", "upstream")
        self.commit = self.git(self.tt, "rev-parse", "HEAD").stdout.strip()

        self.git(self.base, "init", "-q", "--bare", "-b", "main", str(self.remote))

        self.proj.mkdir()
        self.git(self.proj, "init", "-q", "-b", "main")
        (self.proj / "scripts" / "hooks").mkdir(parents=True)
        shutil.copy2(REPO / "scripts" / "check_tooltempest_lock.py", self.proj / "scripts")
        shutil.copy2(REPO / "scripts" / "install-hooks.sh", self.proj / "scripts")
        for hook in ("pre-commit", "pre-push"):
            shutil.copy2(REPO / "scripts" / "hooks" / hook, self.proj / "scripts" / "hooks" / hook)
        (self.proj / LOCK).write_text(self.lock_text())
        (self.proj / "README.md").write_text("readme\n")
        info = self.proj / ".git" / "info"
        info.mkdir(exist_ok=True)
        with open(info / "exclude", "a", encoding="utf-8") as handle:
            handle.write(f"/{REL}\n")  # the vendored file stays untracked, as in Radar
            handle.write(f"/{DOCOPS_REL}\n")  # so does the materialized DocOps checker
            handle.write(f"/{PIN_REL}\n")  # and the materialized pin check
            handle.write(f"/{EVIDENCE_REL}\n")  # and the materialized evidence tool
            handle.write(f"/{ADR_REL}\n")  # and the materialized ADR citation check
            handle.write("/scripts/docops_core/\n")  # with the package it imports
        self.core(self.proj)
        self.git(self.proj, "add", "-A")
        self.git(self.proj, "commit", "-q", "-m", "init")
        self.git(self.proj, "remote", "add", "origin", str(self.remote))
        self.git(self.proj, "push", "-q", "origin", "main")

    def clone(self):
        self.clones += 1
        target = self.base / f"clone{self.clones}"
        self.git(self.base, "clone", "-q", str(self.remote), str(target))
        return target

    # -- operations ----------------------------------------------------------
    def materialize(self, cwd, data=VENDORED):
        path = Path(cwd) / REL
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def core(self, cwd):
        """Place the (stub) DocOps checker, pin check, evidence tool and ADR check where the materializer would."""
        for rel, body in ((DOCOPS_REL, STUB_DOCOPS), (PIN_REL, STUB_PIN), (EVIDENCE_REL, STUB_EVIDENCE), (ADR_REL, STUB_ADR)):
            path = Path(cwd) / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")

    def docops_calls(self):
        log = Path(self.env["STUB_DOCOPS_LOG"])
        if not log.exists():
            return []
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]

    def adr_calls(self):
        """The stdin of every call of the ADR check stub, one string per call."""
        log = Path(self.env["STUB_ADR_LOG"])
        if not log.exists():
            return []
        return log.read_text(encoding="utf-8").split("CALL\n")[1:]

    def pin_calls(self):
        log = Path(self.env["STUB_PIN_LOG"])
        if not log.exists():
            return []
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]

    def scan_calls(self):
        log = Path(self.env["STUB_SCAN_LOG"])
        if not log.exists():
            return []
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]

    def evidence_calls(self):
        log = Path(self.env["STUB_EVIDENCE_LOG"])
        if not log.exists():
            return []
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]

    def install(self, cwd):
        return self.run(["bash", "scripts/install-hooks.sh"], cwd)

    def hook_files(self, cwd):
        hooks = Path(cwd) / ".git" / "hooks"
        return sorted(p.name for p in hooks.iterdir() if not p.name.endswith(".sample"))

    def commit_cmd(self, cwd, message, *args, hooks=True):
        prefix = [] if hooks else ["-c", f"core.hooksPath={os.devnull}"]
        return self.run(["git", *prefix, "commit", "-q", "-m", message, *args], cwd)

    def push(self, cwd, *refs, dry_run=False):
        flags = ["--dry-run"] if dry_run else []
        return self.run(["git", "push", *flags, "origin", *refs], cwd)

    def head(self, cwd):
        return self.git(cwd, "rev-parse", "HEAD").stdout.strip()

    def remote_heads(self):
        return self.git(self.proj, "ls-remote", "--heads", "origin").stdout

    def stage_readme(self, cwd, content):
        (Path(cwd) / "README.md").write_text(content)
        self.git(cwd, "add", "README.md")

    def make_orphan(self, cwd, branch, files):
        """Create `branch` through plumbing with an unrelated root commit; it never contains the lock."""
        index = {"GIT_INDEX_FILE": str(self.base / f"idx-{branch}")}
        for name, content in files.items():
            blob = self.git(cwd, "hash-object", "-w", "--stdin", data=content).stdout.strip()
            self.git(cwd, "update-index", "--add", "--cacheinfo", f"100644,{blob},{name}", extra=index)
        tree = self.git(cwd, "write-tree", extra=index).stdout.strip()
        sha = self.git(cwd, "commit-tree", tree, "-m", f"{branch} root").stdout.strip()
        self.git(cwd, "branch", "-f", branch, sha)
        return sha

    def block(self, name, cwd, **extra):
        env = {"TT": str(self.tt)}
        env.update(extra)
        return self.run(["sh", "-c", adr_block(name)], cwd, env)


@pytest.fixture
def lab(tmp_path):
    return Lab(tmp_path)


@pytest.fixture
def active(lab):
    """The project with the vendored file materialized and the guard hooks installed."""
    lab.materialize(lab.proj)
    ok(lab.install(lab.proj))
    return lab


# --- 7.1 fresh clone and ordinary working scenarios ----------------------------

def test_f1_fresh_clone_without_the_guard_commits_and_pushes_as_before(lab):
    c = lab.clone()
    assert lab.hook_files(c) == []
    assert not (c / REL).exists()
    lab.stage_readme(c, "changed\n")
    ok(lab.commit_cmd(c, "doc"))
    ok(lab.push(c, "main"))
    # the documented limit: an unprotected clone accepts a lock that matches no file
    (c / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
    lab.git(c, "add", LOCK)
    ok(lab.commit_cmd(c, "unprotected"))


def test_f2_installer_refuses_in_a_clone_without_the_file_and_changes_nothing(lab):
    c = lab.clone()
    result = blocked(lab.install(c))
    assert "materialized" in text(result)
    assert lab.hook_files(c) == []
    lab.stage_readme(c, "still works\n")
    ok(lab.commit_cmd(c, "doc"))
    ok(lab.push(c, "main"))


def test_f3_materialize_block_then_install_then_git_runs_the_hook(lab):
    c = lab.clone()
    ok(lab.block("materialize", c))
    assert (c / REL).read_bytes() == VENDORED
    lab.core(c)  # the DocOps checker the hooks also run (ADR-0026)
    ok(lab.install(c))
    assert lab.hook_files(c) == ["pre-commit", "pre-push"]
    result = ok(lab.git(c, "hook", "run", "pre-commit", check=False))
    assert "nothing to verify" in text(result)


def test_f4_missing_file_blocks_the_push_until_it_is_rematerialized(active):
    lab, p = active, active.proj
    lab.stage_readme(p, "a\n")
    ok(lab.commit_cmd(p, "a"))
    (p / REL).unlink()
    result = blocked(lab.push(p, "main"))
    assert "is not materialized" in text(result)
    assert "docs/adr/0025" in text(result)
    assert "push blocked" in text(result)
    ok(lab.block("materialize", p))
    ok(lab.push(p, "main"))


@pytest.mark.parametrize("file_present", [True, False])
def test_f5_t_del2_branch_that_never_had_the_lock_is_not_applicable(active, file_present):
    lab, p = active, active.proj
    if not file_present:
        (p / REL).unlink()
    lab.make_orphan(p, "vault", {"01_Data/a.md": "data\n"})
    result = ok(lab.push(p, "vault"))
    assert "N/A" in text(result)
    assert "refs/heads/vault" in lab.remote_heads()


def test_f6_linked_worktree_shares_the_hooks_and_checks_its_own_file(active):
    lab, p = active, active.proj
    wt = lab.base / "wt"
    lab.git(p, "worktree", "add", "-q", "-b", "wtb", str(wt))
    assert not (wt / REL).exists()  # an untracked file does not follow into a new worktree
    lab.stage_readme(wt, "worktree\n")
    # the pin check is looked up in this worktree only (ADR-0031): the core must be materialized here too
    result = blocked(lab.commit_cmd(wt, "core not materialized in this worktree"))
    assert "scripts/tt_pin_check.py not found" in text(result)
    lab.core(wt)
    ok(lab.commit_cmd(wt, "no lock in this commit"))
    (wt / LOCK).write_text(lab.lock_text(repository="file:///other"))
    lab.git(wt, "add", LOCK)
    result = blocked(lab.commit_cmd(wt, "lock without the file"))
    assert "is not materialized" in text(result)
    lab.materialize(wt)
    ok(lab.commit_cmd(wt, "lock with the file"))


def test_f6_data_only_worktree_uses_the_checker_of_the_main_worktree(active):
    lab, p = active, active.proj
    lab.make_orphan(p, "vault", {"d.md": "1\n"})
    vwt = lab.base / "vwt"
    lab.git(p, "worktree", "add", "-q", str(vwt), "vault")
    assert not (vwt / "scripts").exists()
    (vwt / "d.md").write_text("2\n")
    lab.git(vwt, "add", "d.md")
    ok(lab.commit_cmd(vwt, "data"))
    result = ok(lab.push(vwt, "vault"))
    assert "N/A" in text(result)


def test_f7_commit_that_does_not_touch_the_lock_passes_with_an_explicit_message(active):
    lab, p = active, active.proj
    lab.stage_readme(p, "doc\n")
    result = ok(lab.commit_cmd(p, "doc"))
    assert "nothing to verify" in text(result)


# --- 7.2 index, working tree and pushed commit ---------------------------------

def test_x1_bad_lock_in_the_index_good_one_in_the_working_tree_blocks_the_commit(active):
    lab, p = active, active.proj
    head = lab.head(p)
    (p / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
    lab.git(p, "add", LOCK)
    (p / LOCK).write_text(lab.lock_text())
    result = blocked(lab.commit_cmd(p, "x1"))
    assert BAD_SHA in text(result) and "lock source: index" in text(result)
    assert "commit blocked" in text(result)
    assert lab.head(p) == head


def test_x2_good_lock_in_the_index_bad_one_in_the_working_tree_commits_with_a_warning(active):
    lab, p = active, active.proj
    (p / LOCK).write_text(lab.lock_text(repository="file:///other"))
    lab.git(p, "add", LOCK)
    (p / LOCK).write_text(lab.lock_text(repository="file:///other", sha256=BAD_SHA))
    result = ok(lab.commit_cmd(p, "x2"))
    assert "WARNING" in text(result)
    assert json.loads(lab.git(p, "show", f"HEAD:{LOCK}").stdout)["sha256"] == VENDORED_SHA


def test_x3_commit_a_checks_the_lock_it_is_about_to_stage(active):
    lab, p = active, active.proj
    head = lab.head(p)
    (p / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
    result = blocked(lab.commit_cmd(p, "x3", "-a"))
    assert BAD_SHA in text(result)
    assert lab.head(p) == head


def test_x4_partial_commit_through_a_temporary_index_is_checked(active):
    lab, p = active, active.proj
    head = lab.head(p)
    (p / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
    blocked(lab.commit_cmd(p, "x4", "--", LOCK))
    assert lab.head(p) == head
    (p / LOCK).write_text(lab.lock_text(repository="file:///other"))
    ok(lab.commit_cmd(p, "x4 good", "--", LOCK))


def test_x5_staged_removal_of_the_lock_blocks_the_commit(active):
    lab, p = active, active.proj
    head = lab.head(p)
    lab.git(p, "rm", "-q", LOCK)
    result = blocked(lab.commit_cmd(p, "x5"))
    assert "not present in the index" in text(result)
    assert lab.head(p) == head


def test_x5_renaming_the_lock_away_blocks_the_commit(active):
    lab, p = active, active.proj
    head = lab.head(p)
    lab.git(p, "mv", LOCK, "other.json")  # rename detection would list only the new path
    result = blocked(lab.commit_cmd(p, "rename the lock away"))
    assert "not present in the index" in text(result)
    assert lab.head(p) == head


def test_staged_malformed_lock_blocks_the_commit_with_an_error(active):
    lab, p = active, active.proj
    (p / LOCK).write_text(lab.lock_text(extra="x"))
    lab.git(p, "add", LOCK)
    result = blocked(lab.commit_cmd(p, "malformed"))
    assert "unsupported lock field" in text(result)


def test_t_del1_removed_lock_is_a_violation_not_not_applicable(active):
    lab, p = active, active.proj
    lab.git(p, "checkout", "-q", "-b", "gone")
    lab.git(p, "rm", "-q", LOCK)
    ok(lab.commit_cmd(p, "drop the lock", hooks=False))
    lab.stage_readme(p, "later work\n")
    ok(lab.commit_cmd(p, "later work", hooks=False))
    # neither the tip nor its parent carries the lock: a parent-based signal would say N/A
    assert lab.git(p, "ls-tree", "HEAD", "--", LOCK).stdout.strip() == ""
    assert lab.git(p, "ls-tree", "HEAD~1", "--", LOCK).stdout.strip() == ""
    result = blocked(lab.push(p, "gone"))
    assert "was removed" in text(result)
    assert "N/A" not in text(result)
    assert "refs/heads/gone" not in lab.remote_heads()


def test_x6_bad_lock_committed_then_working_lock_fixed_still_blocks_the_push(active):
    lab, p = active, active.proj
    remote_before = lab.remote_heads()
    (p / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
    lab.git(p, "add", LOCK)
    ok(lab.commit_cmd(p, "bad lock", hooks=False))
    (p / LOCK).write_text(lab.lock_text())  # working copy repaired, commit still carries the bad lock
    result = blocked(lab.push(p, "main"))
    assert "lock source: rev:" in text(result) and BAD_SHA in text(result)
    assert lab.remote_heads() == remote_before


def test_x7_good_lock_committed_working_lock_corrupted_afterwards_still_pushes(active):
    lab, p = active, active.proj
    lab.stage_readme(p, "work\n")
    ok(lab.commit_cmd(p, "work"))
    # only the working-tree hash is wrong; the pushed commit carries the good lock
    (p / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
    ok(lab.push(p, "main"))


def test_x8_one_bad_ref_blocks_the_whole_push(active):
    lab, p = active, active.proj
    remote_before = lab.remote_heads()
    lab.git(p, "checkout", "-q", "-b", "good")
    lab.stage_readme(p, "good\n")
    ok(lab.commit_cmd(p, "good"))
    lab.git(p, "checkout", "-q", "main")
    lab.git(p, "checkout", "-q", "-b", "bad")
    (p / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
    lab.git(p, "add", LOCK)
    ok(lab.commit_cmd(p, "bad", hooks=False))
    blocked(lab.push(p, "good", "bad"))
    assert lab.remote_heads() == remote_before


def test_x9_valid_lock_for_a_different_file_version_blocks_until_that_version_is_materialized(active):
    lab, p = active, active.proj
    (p / LOCK).write_text(lab.lock_text(sha256=OTHER_SHA))
    lab.git(p, "add", LOCK)
    ok(lab.commit_cmd(p, "repin without materializing", hooks=False))
    result = blocked(lab.push(p, "main"))
    assert OTHER_SHA in text(result) and VENDORED_SHA in text(result)
    lab.materialize(p, OTHER)
    ok(lab.push(p, "main"))


def test_x10_git_dispatches_the_installed_hooks(active):
    lab, p = active, active.proj
    lab.stage_readme(p, "ahead\n")
    ok(lab.commit_cmd(p, "ahead"))
    result = ok(lab.push(p, "main", dry_run=True))
    assert "[pre-push] All checks passed." in text(result)
    ok(lab.git(p, "hook", "run", "pre-commit", check=False))
    (p / REL).unlink()
    blocked(lab.push(p, "main", dry_run=True))  # the hook, not Git, decides


def test_checker_error_at_the_pushed_tip_blocks_the_push(active):
    lab, p = active, active.proj
    (p / LOCK).write_text(lab.lock_text(extra="x"))
    lab.git(p, "add", LOCK)
    ok(lab.commit_cmd(p, "malformed lock", hooks=False))
    result = blocked(lab.push(p, "main"))
    assert "unsupported lock field" in text(result)
    assert "push blocked" in text(result)


def test_missing_checker_blocks_instead_of_passing_silently(active):
    lab, p = active, active.proj
    lab.stage_readme(p, "work\n")
    ok(lab.commit_cmd(p, "work"))
    (p / "scripts" / "check_tooltempest_lock.py").unlink()
    result = blocked(lab.push(p, "main"))
    assert "not found" in text(result)
    (p / LOCK).write_text(lab.lock_text(repository="file:///other"))
    lab.git(p, "add", LOCK)
    result = blocked(lab.commit_cmd(p, "lock change"))
    assert "not found" in text(result)


def check_out_data_only_branch_in_the_main_worktree(lab, p):
    """Leave the main working copy itself (not a linked worktree) on a data-only branch.

    The checker is tracked on main, so it disappears from this working tree, and
    the main-worktree fallback of the hook then points at the same missing file.
    """
    lab.make_orphan(p, "vault", {"01_Data/a.md": "data\n"})
    lab.git(p, "checkout", "-q", "vault")
    assert not (p / "scripts" / "check_tooltempest_lock.py").exists()
    assert (p / ".git").is_dir()


def test_main_worktree_on_a_data_only_branch_pushes_it_as_not_applicable(active):
    lab, p = active, active.proj
    check_out_data_only_branch_in_the_main_worktree(lab, p)
    result = ok(lab.push(p, "vault"))
    assert "N/A" in text(result)  # the checker cannot run; the hook decides from history alone
    assert "scripts/check_tooltempest_lock.py not found" in text(result)
    assert "refs/heads/vault" in lab.remote_heads()


@pytest.mark.parametrize("refs", [("main",), ("gone",), ("vault", "main")])
def test_missing_checker_in_the_main_worktree_still_blocks_refs_that_had_the_lock(active, refs):
    lab, p = active, active.proj
    lab.stage_readme(p, "work\n")
    ok(lab.commit_cmd(p, "work"))
    lab.git(p, "checkout", "-q", "-b", "gone")
    lab.git(p, "rm", "-q", LOCK)
    ok(lab.commit_cmd(p, "drop the lock", hooks=False))
    lab.git(p, "checkout", "-q", "main")
    check_out_data_only_branch_in_the_main_worktree(lab, p)
    before = lab.remote_heads()
    result = blocked(lab.push(p, *refs))
    assert "not found" in text(result)
    assert "push blocked" in text(result)
    assert lab.remote_heads() == before


def test_missing_checker_and_a_failing_history_lookup_blocks_even_a_data_only_branch(active):
    lab, p = active, active.proj
    check_out_data_only_branch_in_the_main_worktree(lab, p)
    # an invalid log.date makes `git log` (and only it) fail, as a real lookup failure would
    broken_log = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "log.date", "GIT_CONFIG_VALUE_0": "bogus"}
    result = blocked(lab.run(["git", "push", "origin", "vault"], p, extra=broken_log))
    assert "cannot verify" in text(result)
    assert "push blocked" in text(result)
    assert "refs/heads/vault" not in lab.remote_heads()


def build_branch_whose_merged_side_branch_carried_and_dropped_the_lock(lab, p):
    """`hist` never has the lock at its tip or on its first-parent line, yet a merged side branch had it."""
    no_hooks = ["-c", f"core.hooksPath={os.devnull}"]
    lab.make_orphan(p, "hist", {"f": "a\n"})
    lab.git(p, "checkout", "-q", "hist")
    lab.git(p, "checkout", "-q", "-b", "side")
    (p / LOCK).write_text(lab.lock_text())
    lab.git(p, "add", LOCK)
    ok(lab.commit_cmd(p, "add the lock", hooks=False))
    lab.git(p, "rm", "-q", LOCK)
    ok(lab.commit_cmd(p, "drop the lock", hooks=False))
    lab.git(p, "checkout", "-q", "hist")
    (p / "f").write_text("b\n")
    lab.git(p, "add", "f")
    ok(lab.commit_cmd(p, "hist moves on", hooks=False))
    lab.git(p, "-c", f"core.hooksPath={os.devnull}", "merge", "-q", "--no-ff", "side", "-m", "merge")
    assert lab.git(p, "ls-tree", "hist", "--", LOCK).stdout.strip() == ""
    lab.git(p, "checkout", "-q", "main")


def test_lock_dropped_on_a_merged_side_branch_blocks_the_push_with_the_checker(active):
    lab, p = active, active.proj
    build_branch_whose_merged_side_branch_carried_and_dropped_the_lock(lab, p)
    result = blocked(lab.push(p, "hist"))
    assert "was removed" in text(result)
    assert "refs/heads/hist" not in lab.remote_heads()


def test_lock_dropped_on_a_merged_side_branch_blocks_the_push_without_the_checker(active):
    lab, p = active, active.proj
    build_branch_whose_merged_side_branch_carried_and_dropped_the_lock(lab, p)
    (p / "scripts" / "check_tooltempest_lock.py").unlink()
    result = blocked(lab.push(p, "hist"))
    assert "cannot verify" in text(result)
    assert "N/A" not in text(result)
    assert "refs/heads/hist" not in lab.remote_heads()


def test_deleting_a_ref_is_not_checked(active):
    lab, p = active, active.proj
    lab.git(p, "branch", "short-lived")
    ok(lab.push(p, "short-lived"))
    result = ok(lab.push(p, ":short-lived"))
    assert "ref deletion" in text(result)
    assert "refs/heads/short-lived" not in lab.remote_heads()


# --- 7.3 the DocOps checker in the hooks (ADR-0026) ----------------------------

def push_stdin_calls(lab):
    return [c for c in lab.docops_calls() if "--push-stdin" in c["argv"]]


def test_d1_pre_commit_runs_the_checker_on_the_staged_tree(active):
    lab, p = active, active.proj
    lab.stage_readme(p, "doc\n")
    ok(lab.commit_cmd(p, "doc"))
    (call,) = lab.docops_calls()
    assert call["argv"][0] == "check" and call["argv"][-2:] == ["--tree", "index"]
    assert call["argv"][1] == "--repo" and Path(call["argv"][2]).resolve() == p.resolve()


@pytest.mark.parametrize("code", ["1", "2", "3"])
def test_d2_pre_commit_blocks_on_every_nonzero_checker_exit(active, code):
    lab, p = active, active.proj
    head = lab.head(p)
    lab.stage_readme(p, "doc\n")
    result = blocked(lab.run(["git", "commit", "-q", "-m", "doc"], p, extra={"STUB_DOCOPS_EXIT": code}))
    assert "docops check failed; commit blocked" in text(result)
    assert lab.head(p) == head


def test_d3_pre_commit_blocks_when_the_checker_is_missing(active):
    lab, p = active, active.proj
    head = lab.head(p)
    (p / DOCOPS_REL).unlink()
    lab.stage_readme(p, "doc\n")
    result = blocked(lab.commit_cmd(p, "doc"))
    assert "scripts/docops.py not found" in text(result) and "commit blocked" in text(result)
    for needle in MATERIALIZE_HINT:
        assert needle in text(result)
    assert lab.head(p) == head


def test_d4_data_only_worktree_uses_the_checker_of_the_main_worktree(active):
    lab, p = active, active.proj
    lab.make_orphan(p, "vault", {"d.md": "1\n"})
    vwt = lab.base / "vwt"
    lab.git(p, "worktree", "add", "-q", str(vwt), "vault")
    assert not (vwt / "scripts").exists()
    (vwt / "d.md").write_text("2\n")
    lab.git(vwt, "add", "d.md")
    ok(lab.commit_cmd(vwt, "data"))
    (call,) = lab.docops_calls()
    assert Path(call["argv"][2]).resolve() == vwt.resolve()


def test_d5_pre_push_gives_the_checker_the_captured_ref_updates_once(active):
    lab, p = active, active.proj
    old = lab.git(p, "rev-parse", "origin/main").stdout.strip()
    lab.stage_readme(p, "work\n")
    ok(lab.commit_cmd(p, "work"))
    new = lab.head(p)
    result = ok(lab.push(p, "main"))
    assert "All checks passed" in text(result)
    (call,) = push_stdin_calls(lab)
    assert call["stdin"] == f"refs/heads/main {new} refs/heads/main {old}\n"


def test_d5_two_refs_reach_both_the_lock_guard_and_the_checker_from_one_capture(active):
    lab, p = active, active.proj
    lab.git(p, "branch", "second")
    lab.stage_readme(p, "work\n")
    ok(lab.commit_cmd(p, "work"))
    tips = {"main": lab.head(p), "second": lab.git(p, "rev-parse", "second").stdout.strip()}
    assert tips["main"] != tips["second"]  # two different tips, so each ref has its own observable
    result = ok(lab.push(p, "main", "second"))
    assert "All checks passed" in text(result)
    # the checker received both ref updates, in one call
    (call,) = push_stdin_calls(lab)
    lines = call["stdin"].splitlines()
    assert sorted(line.split()[0] for line in lines) == ["refs/heads/main", "refs/heads/second"]
    # the lock guard received both refs too: the real lock checker prints one OK line per pushed tip
    for tip in tips.values():
        assert f"lock source: rev:{tip[:7]}" in text(result)
    assert text(result).count("lock source: rev:") == 2


def test_d5_a_push_that_updates_nothing_gives_the_checker_no_input(active):
    lab, p = active, active.proj
    result = ok(lab.push(p, "main"))
    assert "Everything up-to-date" in text(result) and "N/A" in text(result)
    assert push_stdin_calls(lab) == []
    # nothing to check also means no checker is needed
    (p / DOCOPS_REL).unlink()
    ok(lab.push(p, "main"))


@pytest.mark.parametrize("code", ["1", "2", "3"])
def test_d6_pre_push_blocks_on_every_nonzero_checker_exit(active, code):
    lab, p = active, active.proj
    lab.stage_readme(p, "work\n")
    ok(lab.commit_cmd(p, "work"))
    before = lab.remote_heads()
    result = blocked(lab.run(["git", "push", "origin", "main"], p, extra={"STUB_DOCOPS_EXIT": code}))
    assert "docops check failed; push blocked" in text(result)
    assert lab.remote_heads() == before


def test_d7_pre_push_blocks_when_the_checker_is_missing_and_there_are_ref_updates(active):
    lab, p = active, active.proj
    lab.stage_readme(p, "work\n")
    ok(lab.commit_cmd(p, "work"))
    (p / DOCOPS_REL).unlink()
    before = lab.remote_heads()
    result = blocked(lab.push(p, "main"))
    assert "scripts/docops.py not found" in text(result) and "push blocked" in text(result)
    for needle in MATERIALIZE_HINT:
        assert needle in text(result)
    assert lab.remote_heads() == before


def test_d8_a_failing_lock_guard_blocks_before_the_checker_runs(active):
    lab, p = active, active.proj
    (p / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
    lab.git(p, "add", LOCK)
    ok(lab.commit_cmd(p, "bad lock", hooks=False))
    blocked(lab.push(p, "main"))
    assert push_stdin_calls(lab) == []


def test_d9_pre_push_makes_no_freshness_check_against_the_upstream(active):
    lab, p = active, active.proj
    # a reachable upstream that has moved past the pin: the removed advisory step would have warned
    (p / LOCK).write_text(lab.lock_text(repository=str(lab.tt)))
    lab.git(p, "add", LOCK)
    ok(lab.commit_cmd(p, "lock names a reachable upstream"))
    (lab.tt / "later.txt").write_text("later\n")
    lab.git(lab.tt, "add", "later.txt")
    lab.git(lab.tt, "commit", "-q", "-m", "upstream moves on")
    result = ok(lab.push(p, "main"))
    assert "behind ToolTempest" not in text(result) and "drift" not in text(result)
    for hook in ("pre-commit", "pre-push"):
        assert "ls-remote" not in (REPO / "scripts" / "hooks" / hook).read_text(encoding="utf-8")


# --- 7.3b the pin check is the first step of both hooks (ADR-0031) ------------

# --- the ADR citation check (universal rule DR-11, ToolTempest ADR-0026, Radar ADR-0034) ---

CITING_DOC = "docs/ARCHITECTURE.md"


def test_a1_pre_push_gives_the_adr_check_the_captured_ref_updates_once(active):
    lab, p = active, active.proj
    old = lab.git(p, "rev-parse", "origin/main").stdout.strip()
    new = commit_work(lab, p)
    result = ok(lab.push(p, "main"))
    assert "All checks passed" in text(result)
    assert lab.adr_calls() == [f"refs/heads/main {new} refs/heads/main {old}\n"]


def test_a2_two_refs_reach_the_adr_check_in_one_call(active):
    lab, p = active, active.proj
    lab.git(p, "branch", "second")
    commit_work(lab, p)
    ok(lab.push(p, "main", "second"))
    (stdin,) = lab.adr_calls()
    assert sorted(line.split()[0] for line in stdin.splitlines()) == ["refs/heads/main", "refs/heads/second"]


def test_a3_a_push_that_updates_nothing_runs_and_needs_no_adr_check(active):
    lab, p = active, active.proj
    result = ok(lab.push(p, "main"))
    assert "Everything up-to-date" in text(result) and "ADR citation check: N/A" in text(result)
    assert lab.adr_calls() == []
    (p / ADR_REL).unlink()  # nothing to check also means no script is needed
    ok(lab.push(p, "main"))


@pytest.mark.parametrize("code", ["1", "2"])
def test_a4_pre_push_blocks_on_every_nonzero_adr_check_exit(active, code):
    lab, p = active, active.proj
    commit_work(lab, p)
    before = lab.remote_heads()
    result = blocked(lab.run(["git", "push", "origin", "main"], p, extra={"STUB_ADR_EXIT": code}))
    assert "ADR citation check failed; push blocked" in text(result)
    assert lab.remote_heads() == before


def test_a5_pre_push_blocks_when_the_adr_check_is_missing_and_there_are_ref_updates(active):
    lab, p = active, active.proj
    commit_work(lab, p)
    (p / ADR_REL).unlink()
    before = lab.remote_heads()
    result = blocked(lab.push(p, "main"))
    assert "scripts/check-adr-citation.sh not found" in text(result) and "push blocked" in text(result)
    for needle in MATERIALIZE_HINT:
        assert needle in text(result)
    assert lab.remote_heads() == before


def test_a6_a_data_only_worktree_uses_the_adr_check_of_the_main_worktree(active):
    lab, p = active, active.proj
    lab.make_orphan(p, "vault", {"d.md": "1\n"})
    vwt = lab.base / "awt"
    lab.git(p, "worktree", "add", "-q", str(vwt), "vault")
    assert not (vwt / "scripts").exists()
    (vwt / "d.md").write_text("2\n")
    lab.git(vwt, "add", "d.md")
    ok(lab.commit_cmd(vwt, "data"))
    ok(lab.run(["git", "push", "origin", "vault"], vwt))
    (stdin,) = lab.adr_calls()
    assert stdin.split()[0] == "refs/heads/vault"


def test_a7_a_failing_docops_check_blocks_before_the_adr_check_runs(active):
    lab, p = active, active.proj
    commit_work(lab, p)
    blocked(lab.run(["git", "push", "origin", "main"], p, extra={"STUB_DOCOPS_EXIT": "1"}))
    assert lab.adr_calls() == []


def test_a8_a_failing_adr_check_blocks_before_the_evidence_gate_runs(active):
    lab, p = active, active.proj
    commit_work(lab, p)
    blocked(lab.run(["git", "push", "origin", "main"], p, extra={"STUB_ADR_EXIT": "1"}))
    assert lab.evidence_calls() == []


# The same step with the installed script: what it decides on real commits.

@pytest.fixture
def real_adr_check(active):
    """The lab with this repository's installed ADR citation check instead of the stub."""
    script = REPO / ADR_REL
    if not script.is_file():
        pytest.skip("ToolTempest core is not materialized (it is untracked; CI has none)")
    shutil.copy2(script, active.proj / ADR_REL)
    return active


def commit_doc(lab, p, rel, content):
    path = p / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    lab.git(p, "add", rel)
    ok(lab.commit_cmd(p, f"doc {rel}"))


def test_a9_the_installed_check_blocks_a_push_whose_tip_cites_an_adr_by_number(real_adr_check):
    lab, p = real_adr_check, real_adr_check.proj
    commit_doc(lab, p, CITING_DOC, "The design follows ADR-0007.\n")
    before = lab.remote_heads()
    result = blocked(lab.push(p, "main"))
    assert "found ADR-number citation" in text(result) and "ADR citation check failed; push blocked" in text(result)
    assert lab.remote_heads() == before


def test_a10_the_installed_check_passes_a_tip_that_cites_an_adr_only_in_the_backlog(real_adr_check):
    lab, p = real_adr_check, real_adr_check.proj
    commit_doc(lab, p, "docs/BACKLOG.md", "B-001 follows ADR-0007.\n")
    result = ok(lab.push(p, "main"))
    assert "no ADR-number citations" in text(result)


def test_a11_the_installed_check_judges_the_tip_not_the_history(real_adr_check):
    lab, p = real_adr_check, real_adr_check.proj
    commit_doc(lab, p, CITING_DOC, "The design follows ADR-0007.\n")
    commit_doc(lab, p, CITING_DOC, "The design is described here.\n")
    result = ok(lab.push(p, "main"))
    assert "no ADR-number citations" in text(result)


def test_p1_pre_commit_runs_the_pin_check_in_commit_mode_for_this_tree(active):
    lab, p = active, active.proj
    lab.stage_readme(p, "doc\n")
    ok(lab.commit_cmd(p, "doc"))
    (call,) = lab.pin_calls()
    assert call["argv"][0] == "commit" and call["argv"][1] == "--root"
    assert Path(call["argv"][2]).resolve() == p.resolve()
    assert len(lab.docops_calls()) == 1  # a passing pin check lets the later steps run


def test_p2_pre_push_gives_the_pin_check_the_captured_ref_updates_once(active):
    lab, p = active, active.proj
    old = lab.git(p, "rev-parse", "origin/main").stdout.strip()
    lab.stage_readme(p, "work\n")
    ok(lab.commit_cmd(p, "work"))
    new = lab.head(p)
    lab.run(["rm", "-f", str(lab.base / "pin.log")], p)  # only the push is observed
    ok(lab.push(p, "main"))
    (call,) = lab.pin_calls()
    assert call["argv"][:2] == ["push", "--root"] and Path(call["argv"][2]).resolve() == p.resolve()
    assert call["stdin"] == f"refs/heads/main {new} refs/heads/main {old}\n"
    assert len(push_stdin_calls(lab)) == 1  # the checker still gets the same input


@pytest.mark.parametrize("code", ["1", "2"])
def test_p3_pre_commit_ends_with_the_pin_check_exit_code_and_runs_nothing_after_it(active, code):
    lab, p = active, active.proj
    head = lab.head(p)
    (p / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))  # the lock guard would fail on this
    lab.git(p, "add", LOCK)
    result = lab.run(["git", "hook", "run", "pre-commit"], p, extra={"STUB_PIN_EXIT": code})
    assert result.returncode == int(code), text(result)
    assert f"pin check failed (exit {code}); commit blocked" in text(result)
    assert "integrity check failed" not in text(result) and "lock-guard" not in text(result)
    assert lab.docops_calls() == []
    blocked(lab.run(["git", "commit", "-q", "-m", "doc"], p, extra={"STUB_PIN_EXIT": code}))
    assert lab.head(p) == head


@pytest.mark.parametrize("code", ["1", "2"])
def test_p4_pre_push_ends_with_the_pin_check_exit_code_and_runs_nothing_after_it(active, code):
    lab, p = active, active.proj
    (p / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))  # the lock guard would fail on this
    lab.git(p, "add", LOCK)
    ok(lab.commit_cmd(p, "bad lock", hooks=False))
    tip = lab.head(p)
    stdin = f"refs/heads/main {tip} refs/heads/main {'0' * 40}\n"
    # git push reports 1 for any failing hook; the hook file is called once, only to read its own exit code
    result = lab.run(["bash", str(p / ".git" / "hooks" / "pre-push"), "origin", str(lab.remote)], p, extra={"STUB_PIN_EXIT": code}, data=stdin)
    assert result.returncode == int(code), text(result)
    assert f"pin check failed (exit {code}); push blocked" in text(result)
    assert "integrity check failed" not in text(result) and "lock source" not in text(result)
    assert push_stdin_calls(lab) == []
    before = lab.remote_heads()
    blocked(lab.run(["git", "push", "origin", "main"], p, extra={"STUB_PIN_EXIT": code}))
    assert lab.remote_heads() == before


def test_p5_pre_commit_blocks_when_the_pin_check_is_missing_and_the_index_holds_the_lock(active):
    lab, p = active, active.proj
    head = lab.head(p)
    (p / PIN_REL).unlink()
    lab.stage_readme(p, "doc\n")
    result = blocked(lab.commit_cmd(p, "doc"))
    assert "scripts/tt_pin_check.py not found" in text(result) and "commit blocked" in text(result)
    for needle in MATERIALIZE_HINT[:4]:
        assert needle in text(result)
    assert lab.head(p) == head
    assert lab.docops_calls() == []


def test_p6_pre_push_blocks_when_the_pin_check_is_missing_and_a_pushed_ref_holds_the_lock(active):
    lab, p = active, active.proj
    lab.stage_readme(p, "work\n")
    ok(lab.commit_cmd(p, "work"))
    (p / PIN_REL).unlink()
    before = lab.remote_heads()
    result = blocked(lab.push(p, "main"))
    assert "scripts/tt_pin_check.py not found" in text(result) and "push blocked" in text(result)
    assert lab.remote_heads() == before
    assert push_stdin_calls(lab) == []


def test_p7_a_tree_without_the_lock_and_without_the_script_is_skipped_with_a_message(active):
    lab, p = active, active.proj
    lab.make_orphan(p, "vault", {"d.md": "1\n"})
    vwt = lab.base / "vwt"
    lab.git(p, "worktree", "add", "-q", str(vwt), "vault")
    assert not (vwt / "scripts").exists()  # a data-only worktree has no scripts/ of its own
    (vwt / "d.md").write_text("2\n")
    lab.git(vwt, "add", "d.md")
    result = ok(lab.commit_cmd(vwt, "data"))
    assert "tt-pin" in text(result) and "skipped" in text(result)
    result = ok(lab.push(vwt, "vault"))
    assert "tt-pin" in text(result) and "skipped" in text(result)
    assert lab.pin_calls() == []  # the stub of the main worktree is never borrowed


def test_p8_a_push_that_updates_nothing_does_not_run_or_need_the_pin_check(active):
    lab, p = active, active.proj
    ok(lab.push(p, "main"))
    assert lab.pin_calls() == []
    (p / PIN_REL).unlink()
    result = ok(lab.push(p, "main"))
    assert "N/A" in text(result)


# --- 7.3c the secret scan is the last step of pre-push (ADR-0032) ------------------

# What a finding looks like in the scanner's JSON report. The value fields carry a marker
# that must never reach the hook's output; the marker is not a secret.
MARKER = "VALUE-MARKER-MUST-NOT-BE-PRINTED"


def finding(rule, path, line, commit="c" * 40):
    return {"RuleID": rule, "File": path, "StartLine": line, "Commit": commit,
            "Secret": MARKER, "Match": MARKER, "Message": MARKER}


def report(*findings):
    return json.dumps(list(findings))


def commit_work(lab, p, content="work\n"):
    lab.stage_readme(p, content)
    ok(lab.commit_cmd(p, "work"))
    return lab.head(p)


def log_opts(call):
    return call["argv"][call["argv"].index("--log-opts") + 1]


def system_path_without_scanner():
    """A PATH of system directories that holds the tools the hook needs and no Betterleaks."""
    dirs = []
    for tool in ("git", "python3", "bash", "mktemp", "cat", "rm", "dirname", "env"):
        found = next((d for d in ("/usr/bin", "/bin") if os.access(f"{d}/{tool}", os.X_OK)), None)
        if found is None and shutil.which(tool):
            found = os.path.dirname(shutil.which(tool))
        if found is None:
            pytest.skip(f"{tool} not found")
        if found not in dirs:
            dirs.append(found)
    path = os.pathsep.join(dirs)
    if shutil.which("betterleaks", path=path):
        pytest.skip("Betterleaks is installed in a system directory the hook needs")
    return path


def test_s1_a_clean_push_runs_the_scanner_once_over_the_pushed_range_and_passes(active):
    lab, p = active, active.proj
    old = lab.git(p, "rev-parse", "origin/main").stdout.strip()
    new = commit_work(lab, p)
    ok(lab.push(p, "main"))
    (call,) = lab.scan_calls()
    argv = call["argv"]
    assert argv[0] == "git" and Path(argv[1]).resolve() == p.resolve()
    assert Path(call["cwd"]).resolve() == p.resolve()
    for flag in ("--no-banner", "--no-color", "--redact"):
        assert flag in argv
    assert argv[argv.index("-f") + 1] == "json" and argv[argv.index("-r") + 1] == "-"
    assert log_opts(call) == f"{old}..{new}"
    assert "--validation" not in argv  # validation calls live APIs; the hook makes no network call
    assert lab.git(p, "rev-parse", "origin/main").stdout.strip() == new


def test_s2_a_new_branch_is_scanned_from_what_the_remote_does_not_have(active):
    lab, p = active, active.proj
    lab.git(p, "checkout", "-q", "-b", "feature")
    new = commit_work(lab, p)
    ok(lab.push(p, "feature"))
    (call,) = lab.scan_calls()
    assert log_opts(call) == f"{new} --not --remotes=origin"


def test_s3_a_remote_sha_missing_locally_is_scanned_like_a_new_branch(active):
    lab, p = active, active.proj
    new = commit_work(lab, p)
    stdin = f"refs/heads/main {new} refs/heads/main {'1' * 40}\n"
    ok(lab.run(["bash", str(p / ".git" / "hooks" / "pre-push"), "origin", str(lab.remote)], p, data=stdin))
    (call,) = lab.scan_calls()
    assert log_opts(call) == f"{new} --not --remotes=origin"


def test_s4_a_ref_deletion_is_not_scanned(active):
    lab, p = active, active.proj
    lab.git(p, "checkout", "-q", "-b", "gone")
    commit_work(lab, p)
    ok(lab.push(p, "gone"))
    lab.run(["rm", "-f", str(lab.base / "scan.log")], p)
    result = ok(lab.run(["git", "push", "origin", ":refs/heads/gone"], p))
    assert "secret-scan" in text(result) and "ref deletion" in text(result)
    assert lab.scan_calls() == []
    assert "refs/heads/gone" not in lab.remote_heads()


def test_s5_a_push_that_updates_nothing_does_not_run_or_need_the_scanner(active):
    lab, p = active, active.proj
    ok(lab.push(p, "main"))
    assert lab.scan_calls() == []
    (lab.bin / "betterleaks").unlink()
    result = ok(lab.push(p, "main"))
    assert "[secret-scan] pre-push: no ref updates" in text(result)


def test_s6_findings_block_the_push_name_their_locations_and_never_print_the_value(active):
    lab, p = active, active.proj
    commit_work(lab, p)
    before = lab.remote_heads()
    extra = {"STUB_SCAN_EXIT": "1",
             "STUB_SCAN_REPORT": report(finding("github-pat", "cfg.txt", 7, "a" * 40), finding("aws-access-token", "src/x.py", 12, "b" * 40))}
    result = blocked(lab.run(["git", "push", "origin", "main"], p, extra=extra))
    out = text(result)
    assert "cfg.txt:7" in out and "github-pat" in out and "src/x.py:12" in out and "aws-access-token" in out
    assert "a" * 12 in out and "push blocked" in out
    assert MARKER not in out
    assert lab.remote_heads() == before


@pytest.mark.parametrize("code,stdout", [("2", ""), ("1", "not json"), ("1", '{"not": "a list"}'), ("1", "[1]")])
def test_s7_a_scanner_failure_without_a_usable_report_blocks_the_push(active, code, stdout):
    lab, p = active, active.proj
    commit_work(lab, p)
    before = lab.remote_heads()
    result = blocked(lab.run(["git", "push", "origin", "main"], p, extra={"STUB_SCAN_EXIT": code, "STUB_SCAN_REPORT": stdout}))
    assert f"scanner exited {code}" in text(result) and "push blocked" in text(result)
    assert lab.remote_heads() == before


def test_s8_a_report_with_findings_blocks_even_when_the_scanner_exits_zero(active):
    lab, p = active, active.proj
    commit_work(lab, p)
    before = lab.remote_heads()
    result = blocked(lab.run(["git", "push", "origin", "main"], p, extra={"STUB_SCAN_EXIT": "0", "STUB_SCAN_REPORT": report(finding("github-pat", "cfg.txt", 3))}))
    assert "cfg.txt:3" in text(result) and MARKER not in text(result)
    assert lab.remote_heads() == before


def test_s9_a_missing_scanner_blocks_the_push_and_says_how_to_install_it(active):
    lab, p = active, active.proj
    commit_work(lab, p)
    before = lab.remote_heads()
    lab.env["PATH"] = system_path_without_scanner()
    result = blocked(lab.push(p, "main"))
    out = text(result)
    assert "betterleaks not found" in out and "push blocked" in out
    assert "brew install betterleaks" in out and "github.com/betterleaks/betterleaks/releases" in out
    assert lab.scan_calls() == []
    assert lab.remote_heads() == before


@pytest.mark.parametrize("failing", ["pin", "lock-guard", "docops", "adr-check", "evidence"])
def test_s10_the_scan_runs_after_every_other_step(active, failing):
    lab, p = active, active.proj
    extra = {}
    if failing == "pin":
        extra["STUB_PIN_EXIT"] = "1"
    elif failing == "docops":
        extra["STUB_DOCOPS_EXIT"] = "1"
    elif failing == "adr-check":
        extra["STUB_ADR_EXIT"] = "1"
    elif failing == "evidence":
        extra["STUB_EVIDENCE_EXIT"] = "1"
    else:
        (p / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
        lab.git(p, "add", LOCK)
        ok(lab.commit_cmd(p, "bad lock", hooks=False))
    if failing != "lock-guard":
        commit_work(lab, p)
    blocked(lab.run(["git", "push", "origin", "main"], p, extra=extra))
    assert lab.scan_calls() == []


def test_s11_the_scanner_ignores_configuration_from_the_environment(active):
    lab, p = active, active.proj
    commit_work(lab, p)
    extra = {"BETTERLEAKS_CONFIG": "/nonexistent.toml", "GITLEAKS_CONFIG": "/nonexistent.toml",
             "BETTERLEAKS_CONFIG_TOML": "x", "GITLEAKS_CONFIG_TOML": "x"}
    ok(lab.run(["git", "push", "origin", "main"], p, extra=extra))
    (call,) = lab.scan_calls()
    assert call["config"] == {}  # the default rules apply, as in the CI job


def test_s12_a_branch_without_the_lock_in_a_data_only_worktree_is_scanned(active):
    lab, p = active, active.proj
    lab.make_orphan(p, "vault", {"d.md": "1\n"})
    vwt = lab.base / "vwt"
    lab.git(p, "worktree", "add", "-q", str(vwt), "vault")
    (vwt / "d.md").write_text("2\n")
    lab.git(vwt, "add", "d.md")
    ok(lab.commit_cmd(vwt, "data"))
    ok(lab.push(vwt, "vault"))
    (call,) = lab.scan_calls()
    assert Path(call["argv"][1]).resolve() == vwt.resolve()
    assert log_opts(call).endswith(" --not --remotes=origin")


def synthetic_token():
    """A token-shaped value built at run time; it is never written to a tracked file."""
    alphabet = string.ascii_letters + string.digits
    return "gh" + "p_" + "".join(random.SystemRandom().choice(alphabet) for _ in range(36))


@pytest.fixture
def real_scanner(active):
    """The lab with the installed Betterleaks instead of the stub."""
    found = shutil.which("betterleaks")
    if found is None:
        pytest.skip("Betterleaks is not installed")
    active.env["PATH"] = f"{Path(found).parent}{os.pathsep}{os.environ.get('PATH', '')}"
    (active.bin / "betterleaks").unlink()
    return active


def test_s13_real_scanner_lets_a_clean_push_through(real_scanner):
    lab, p = real_scanner, real_scanner.proj
    new = commit_work(lab, p)
    result = ok(lab.push(p, "main"))
    assert "secret-scan" in text(result)
    assert lab.git(p, "rev-parse", "origin/main").stdout.strip() == new


def test_s14_real_scanner_blocks_a_synthetic_secret_and_names_only_its_location(real_scanner):
    lab, p = real_scanner, real_scanner.proj
    token = synthetic_token()
    (p / SCAN_REL).write_text(f"token = {token}\n")
    lab.git(p, "add", SCAN_REL)
    ok(lab.commit_cmd(p, "add a file"))
    before = lab.remote_heads()
    result = blocked(lab.push(p, "main"))
    out = text(result)
    assert f"{SCAN_REL}:1" in out and "push blocked" in out
    assert token not in out and token[4:] not in out
    assert lab.remote_heads() == before


# --- 7.3d the evidence gate in pre-push (ToolTempest ADR-0024, RV-12) ----------

# A check that fails exactly when README.md of the work tree says "broken".
CHECK_LINE = """python3 -c "import sys; sys.exit('broken' in open('README.md').read())"\n"""
EVIDENCE_BLOCK = "evidence gate failed; push blocked"


def evidence_blocked(lab, cwd, *refs, extra=None):
    """Push, expect the evidence step to block it, and expect the remote to be unchanged."""
    before = lab.git(lab.proj, "ls-remote", "origin").stdout
    result = blocked(lab.run(["git", "push", "origin", *(refs or ("main",))], cwd, extra=extra))
    assert EVIDENCE_BLOCK in text(result), text(result)
    assert lab.git(lab.proj, "ls-remote", "origin").stdout == before
    return result


def test_e1_a_code_ref_reaches_the_gate_on_stdin_and_a_pass_lets_it_through(active):
    lab, p = active, active.proj
    old = lab.git(p, "rev-parse", "origin/main").stdout.strip()
    new = commit_work(lab, p)
    ok(lab.push(p, "main"))
    (call,) = lab.evidence_calls()
    assert call["argv"][:2] == ["gate", "--repo"] and Path(call["argv"][2]).resolve() == p.resolve()
    assert call["argv"][3:] == ["--push-stdin"]
    assert call["stdin"] == f"refs/heads/main {new} refs/heads/main {old}\n"


def test_e2_every_ref_is_checked_and_one_refused_ref_blocks_the_whole_push(active):
    lab, p = active, active.proj
    lab.git(p, "branch", "second")
    commit_work(lab, p)
    # git sends the refs in its own order: refusing each one in turn covers "the later ref passes"
    for refused in ("refs/heads/main", "refs/heads/second"):
        (lab.base / "evidence.log").unlink(missing_ok=True)
        result = evidence_blocked(lab, p, "main", "second", extra={"STUB_EVIDENCE_REFUSE_REF": refused})
        assert f"{refused}: no PASS" in text(result)
        assert sorted(c["stdin"].split()[0] for c in lab.evidence_calls()) == ["refs/heads/main", "refs/heads/second"]


@pytest.mark.parametrize("code,output", [
    ("1", "PUSH REFUSE refs=1 evaluated=1 skipped=0"),
    ("2", "PUSH ERROR refs=1 evaluated=1 skipped=0"),
    ("0", "PUSH INERT refs=1 evaluated=1 skipped=0"),
    ("0", "GATE PASS commit=a tree=b\nPUSH INERT refs=1 evaluated=1 skipped=0"),
    ("0", ""),
    ("0", "NOTE PUSH PASS refs=1"),
    ("1", "PUSH PASS refs=1 evaluated=1 skipped=0"),
])
def test_e3_only_a_pass_verdict_with_exit_zero_lets_a_ref_through(active, code, output):
    lab, p = active, active.proj
    commit_work(lab, p)
    result = evidence_blocked(lab, p, extra={"STUB_EVIDENCE_EXIT": code, "STUB_EVIDENCE_OUTPUT": output})
    assert f"exit {code}" in text(result)
    assert output in text(result)  # the verdict of the tool is shown, not swallowed
    assert "evidence.py run" in text(result)


def test_e4_a_missing_tool_blocks_a_code_ref(active):
    lab, p = active, active.proj
    commit_work(lab, p)
    (p / EVIDENCE_REL).unlink()
    result = evidence_blocked(lab, p)
    assert "scripts/evidence.py not found" in text(result)
    for needle in MATERIALIZE_HINT[:4]:
        assert needle in text(result)


def test_e5_a_data_only_branch_is_not_applicable_and_needs_no_tool(active):
    lab, p = active, active.proj
    lab.make_orphan(p, "vault", {"d.md": "1\n"})
    vwt = lab.base / "vwt"
    lab.git(p, "worktree", "add", "-q", str(vwt), "vault")
    assert not (vwt / "scripts").exists()
    result = ok(lab.run(["git", "push", "origin", "vault"], vwt, extra={"STUB_EVIDENCE_EXIT": "1"}))
    assert "[evidence] pre-push: N/A" in text(result)
    assert lab.evidence_calls() == []


def test_e6_a_ref_whose_history_held_the_list_but_never_the_lock_is_code(active):
    lab, p = active, active.proj
    first = lab.make_orphan(p, "listed", {EVIDENCE_LIST: "true\n", "d.md": "1\n"})
    bare = lab.make_orphan(p, "bare", {"d.md": "1\n"})
    tree = lab.git(p, "rev-parse", f"{bare}^{{tree}}").stdout.strip()
    tip = lab.git(p, "commit-tree", tree, "-p", first, "-m", "drop the list").stdout.strip()
    lab.git(p, "branch", "-f", "listed", tip)
    evidence_blocked(lab, p, "listed", extra={"STUB_EVIDENCE_EXIT": "1"})
    (call,) = lab.evidence_calls()
    assert call["stdin"].startswith(f"refs/heads/listed {tip} ")


def test_e7_a_tag_is_checked_by_its_commit(active):
    lab, p = active, active.proj
    commit_work(lab, p)
    lab.git(p, "tag", "-a", "v1", "-m", "v1")
    tag_oid = lab.git(p, "rev-parse", "v1").stdout.strip()
    evidence_blocked(lab, p, "v1", extra={"STUB_EVIDENCE_OUTPUT": "GATE INERT commit=a tree=b"})
    ok(lab.push(p, "v1"))
    for call in lab.evidence_calls():
        assert call["argv"][3:] == ["--commit", tag_oid] and call["stdin"] is None


def test_e8_a_deletion_and_a_push_that_updates_nothing_do_not_call_the_gate(active):
    lab, p = active, active.proj
    lab.git(p, "branch", "short-lived")
    ok(lab.push(p, "short-lived"))
    (lab.base / "evidence.log").unlink(missing_ok=True)
    result = ok(lab.run(["git", "push", "origin", ":refs/heads/short-lived"], p, extra={"STUB_EVIDENCE_EXIT": "1"}))
    assert "[evidence] pre-push: refs/heads/short-lived is a ref deletion" in text(result)
    (p / EVIDENCE_REL).unlink()  # nothing to check also means no tool is needed
    result = ok(lab.push(p, "main"))
    assert "[evidence] pre-push: no ref updates" in text(result)
    assert lab.evidence_calls() == []


def test_e9_a_failing_docops_check_blocks_before_the_gate_runs(active):
    lab, p = active, active.proj
    commit_work(lab, p)
    blocked(lab.run(["git", "push", "origin", "main"], p, extra={"STUB_DOCOPS_EXIT": "1"}))
    assert lab.evidence_calls() == []


# The same step with the materialized tool: what it decides on real records.

@pytest.fixture
def real_evidence(active):
    """The lab with this repository's materialized evidence tool instead of the stub."""
    tool = REPO / EVIDENCE_REL
    package = REPO / "scripts" / "docops_core"
    if not tool.is_file() or not package.is_dir():
        pytest.skip("ToolTempest core is not materialized (it is untracked; CI has none)")
    shutil.copy2(tool, active.proj / EVIDENCE_REL)
    shutil.copytree(package, active.proj / "scripts" / "docops_core", ignore=shutil.ignore_patterns("__pycache__"))
    return active


def commit_list(lab, cwd, body=CHECK_LINE):
    (Path(cwd) / EVIDENCE_LIST).write_text(body)
    lab.git(cwd, "add", EVIDENCE_LIST)
    ok(lab.commit_cmd(cwd, "list"))


def record(lab, cwd):
    return lab.run(["python3", EVIDENCE_REL, "run"], cwd)


def test_v1_a_push_needs_a_passing_record_of_exactly_the_pushed_tree(real_evidence):
    lab, p = real_evidence, real_evidence.proj
    commit_list(lab, p)
    assert "GREEN_NOW=no RED_BEFORE=no runs=0" in text(evidence_blocked(lab, p))
    ok(record(lab, p))
    assert "GREEN_NOW=yes" in text(ok(lab.push(p, "main")))
    commit_work(lab, p, "one more change\n")
    assert "GREEN_NOW=no RED_BEFORE=no runs=0" in text(evidence_blocked(lab, p))


def test_v2_a_failing_check_refuses_the_push_and_the_fix_shows_the_red_record(real_evidence):
    lab, p = real_evidence, real_evidence.proj
    commit_list(lab, p)
    commit_work(lab, p, "broken\n")
    assert "exit=1 fit=yes" in text(blocked(record(lab, p)))
    assert "GREEN_NOW=no RED_BEFORE=no runs=1 red=1" in text(evidence_blocked(lab, p))
    commit_work(lab, p, "fixed\n")
    ok(record(lab, p))
    assert "GREEN_NOW=yes RED_BEFORE=yes" in text(ok(lab.push(p, "main")))


@pytest.mark.parametrize("change,needle", [
    ("removed", "LIST_REMOVED"),
    ("emptied", ".evidence-checks holds no command"),
])
def test_v3_a_removed_or_emptied_list_is_refused(real_evidence, change, needle):
    lab, p = real_evidence, real_evidence.proj
    commit_list(lab, p)
    ok(record(lab, p))
    ok(lab.push(p, "main"))
    if change == "removed":
        lab.git(p, "rm", "-q", EVIDENCE_LIST)
        ok(lab.commit_cmd(p, "drop the list"))
    else:
        commit_list(lab, p, "# every check removed\n")
    assert "RUN INERT" in text(ok(record(lab, p)))  # the tool alone exits 0 here
    assert needle in text(evidence_blocked(lab, p))


@pytest.mark.parametrize("body", [None, "", "# no command\n\n"])
def test_v4_a_code_ref_that_never_had_a_command_is_refused(real_evidence, body):
    lab, p = real_evidence, real_evidence.proj
    if body is None:
        commit_work(lab, p)
    else:
        commit_list(lab, p, body)
    ok(record(lab, p))
    assert "PUSH INERT" in text(evidence_blocked(lab, p))


def test_v5_a_tag_needs_the_record_of_its_commit(real_evidence):
    lab, p = real_evidence, real_evidence.proj
    commit_list(lab, p)
    ok(record(lab, p))
    lab.git(p, "tag", "-a", "v1", "-m", "v1")
    assert "GATE PASS" in text(ok(lab.push(p, "v1")))
    commit_work(lab, p)
    lab.git(p, "tag", "v2")
    assert "GATE REFUSE" in text(evidence_blocked(lab, p, "v2"))


def test_v6_a_linked_worktree_records_and_pushes_its_own_tree(real_evidence):
    lab, p = real_evidence, real_evidence.proj
    commit_list(lab, p)
    ok(record(lab, p))
    ok(lab.push(p, "main"))
    wt = lab.base / "wt"
    lab.git(p, "worktree", "add", "-q", "-b", "wtb", str(wt))
    lab.core(wt)
    lab.materialize(wt)
    shutil.copy2(p / EVIDENCE_REL, wt / EVIDENCE_REL)
    shutil.copytree(p / "scripts" / "docops_core", wt / "scripts" / "docops_core")
    commit_work(lab, wt, "in the worktree\n")
    assert "runs=0" in text(evidence_blocked(lab, wt, "wtb"))
    ok(record(lab, wt))
    assert "LIST=same" in text(ok(lab.push(wt, "wtb")))


# --- 7.4 the documented recovery blocks (extracted from the ADR) ---------------

def leftovers(lab, cwd):
    found = [p.name for p in (Path(cwd) / "scripts").iterdir() if p.name.startswith(".materialize.")]
    found += [p.name for p in lab.tmp.iterdir()]
    return found


def test_t_rec1_materialize_installs_a_verified_file(lab):
    c = lab.clone()
    ok(lab.block("materialize", c))
    assert hashlib.sha256((c / REL).read_bytes()).hexdigest() == VENDORED_SHA
    result = ok(lab.run(["python3", "scripts/check_tooltempest_lock.py"], c))
    assert "OK" in text(result)
    assert leftovers(lab, c) == []


def test_t_rec2_materialize_with_a_failing_git_show_installs_nothing(lab):
    c = lab.clone()
    (c / LOCK).write_text(lab.lock_text(commit="b" * 40))
    result = blocked(lab.block("materialize", c))
    assert "git show" in text(result)
    assert not (c / REL).exists()
    assert leftovers(lab, c) == []


def test_t_rec3_materialize_with_a_wrong_lock_hash_installs_nothing(lab):
    c = lab.clone()
    (c / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
    result = blocked(lab.block("materialize", c))
    assert BAD_SHA in text(result) and VENDORED_SHA in text(result)
    assert not (c / REL).exists()
    assert leftovers(lab, c) == []


def test_t_rec4_materialize_never_overwrites_an_existing_file(lab):
    c = lab.clone()
    lab.materialize(c, b"someone's work in progress\n")
    result = blocked(lab.block("materialize", c))
    assert "already exists" in text(result)
    assert (c / REL).read_bytes() == b"someone's work in progress\n"
    assert leftovers(lab, c) == []


def test_t_rec5_verify_upstream_reports_a_match(lab):
    result = ok(lab.block("verify-upstream", lab.proj))
    assert "MATCH" in text(result) and "MISMATCH" not in text(result)
    assert leftovers(lab, lab.proj) == []


def test_t_rec6_verify_upstream_reports_a_mismatch(lab):
    (lab.proj / LOCK).write_text(lab.lock_text(sha256=BAD_SHA))
    result = blocked(lab.block("verify-upstream", lab.proj))
    assert "MISMATCH" in text(result)
    assert leftovers(lab, lab.proj) == []


def test_t_rec7_verify_upstream_does_not_report_a_result_when_git_show_fails(lab):
    (lab.proj / LOCK).write_text(lab.lock_text(commit="b" * 40))
    result = blocked(lab.block("verify-upstream", lab.proj))
    combined = text(result)
    assert "ERROR" in combined
    assert "MATCH" not in combined and "MISMATCH" not in combined
    assert EMPTY_INPUT_SHA not in combined  # the hash of empty input is what a failed pipe would have produced
    assert leftovers(lab, lab.proj) == []
