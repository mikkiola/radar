#!/usr/bin/env bash
# Make a fresh clone usable in one command: install the ToolTempest files pinned
# in .tooltempest.lock, put the pinned commit into the ToolTempest cache, verify
# the installation, and install the repository's Git hooks when it has an
# installer for them.
#
# Usage, from anywhere inside the clone:
#   ./bootstrap.sh                 # clones ToolTempest at the pinned commit (network)
#   ./bootstrap.sh PATH_TO_TT      # uses a local ToolTempest checkout instead
# A local checkout must be at the pinned commit with a clean working tree.
# Run it again after every repin. Exit status: 0 on success, non-zero on the
# first failing step.
set -euo pipefail
# A relative path argument is resolved against the caller's directory.
if [ $# -ge 1 ]; then src=$(cd "$1" && pwd); fi
cd "$(git rev-parse --show-toplevel)"

field() { python3 -c 'import json, sys; print(json.load(open(".tooltempest.lock"))[sys.argv[1]])' "$1"; }
commit=$(field commit)

if [ $# -ge 1 ]; then
    head=$(git -C "$src" rev-parse HEAD)
    if [ "$head" != "$commit" ]; then
        echo "bootstrap: $src is at $head, the lock pins $commit" >&2
        exit 1
    fi
    if [ -n "$(GIT_OPTIONAL_LOCKS=0 git -C "$src" status --porcelain --untracked-files=all)" ]; then
        echo "bootstrap: $src has uncommitted or untracked files" >&2
        exit 1
    fi
else
    src=$(mktemp -d "${TMPDIR:-/tmp}/tooltempest.XXXXXX")
    trap 'rm -rf "$src"' EXIT
    git clone -q --no-checkout "$(field repository)" "$src"
    git -C "$src" checkout -q --detach "$commit"
fi

python3 -B "$src/scripts/tooling.py" materialize --root . --source "$src" --apply
# The hooks and verify read the pinned commit from the cache ~/.cache/tooltempest/repo;
# this fetches exactly that commit into it when it is absent.
python3 -B scripts/tooling.py materialize --apply --allow-network >/dev/null
python3 -B scripts/tooling.py verify
if [ -f .githooks/install.sh ]; then
    ./.githooks/install.sh
elif [ -f scripts/install-hooks.sh ]; then
    bash scripts/install-hooks.sh
fi
echo "bootstrap: done (ToolTempest $commit)"
