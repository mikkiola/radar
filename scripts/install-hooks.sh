#!/usr/bin/env bash
# Installs the versioned git hooks from scripts/hooks/ into this repository's
# hooks directory and thereby activates the .tooltempest.lock integrity guard
# (docs/adr/0025-tooltempest-lock-integrity-guard.md). Human-triggered only;
# nothing runs it automatically.
#
# Safety properties (each is covered by tests/test_install_hooks.py):
#   - Preflight first: nothing is written until every check has passed,
#     including "the vendored file is materialized and matches the lock".
#   - An existing hook that differs is backed up as <hook>.pre-lockguard-backup.
#     An existing backup is never overwritten and never deleted. If it differs
#     from the hook about to be replaced (it holds an earlier version), it is
#     moved aside to <hook>.pre-lockguard-backup.superseded-<UTC time> first, so
#     the backup always equals the hook that the rollback and the printed
#     restore command bring back. The preflight refuses the install, before any
#     write, when that name is already taken. A failed move aside or a failed
#     verified copy of the new backup also refuses it, after the earlier backup
#     is back under its name, and changes no hook. A moved-aside file is never
#     read again by this script; every failure message names the files that
#     stay moved aside.
#   - New hook bodies are staged as temporary files first; any failure removes
#     them and changes nothing.
#   - If replacing the second hook fails after the first was replaced, the
#     first is restored from its backup (or removed if it did not exist). The
#     failure message says which of three things happened: no hook was
#     changed, the replaced hooks were restored, or the rollback was incomplete.
#   - Re-running when everything is already installed changes nothing.
#   - Hooks that are not managed here are never read or modified.
# Limitation: the two renames are not one atomic step. If the process is killed
# between them, the previous hooks are in the backups; the manual restore
# commands are printed before any change is made. If the process is killed
# between moving an earlier backup aside and writing the new backup, no hook has
# changed, the backup name is absent and the earlier backup is at its aside
# name; the next run starts from a plain "differs" state and installs.
set -euo pipefail

SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SELF_DIR/.." && pwd)"
SOURCE_DIR="$REPO_ROOT/scripts/hooks"
HOOKS=(pre-commit pre-push)
SUFFIX=".pre-lockguard-backup"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
MOVED_NOTE=""

fail() {
  echo "FAIL: $1" >&2
  if [ -n "$MOVED_NOTE" ]; then
    printf 'NOTE: earlier backups were moved aside and stay there (they are not read again):\n%s' "$MOVED_NOTE" >&2
  fi
  exit 1
}

hooks_dir="$(git -C "$REPO_ROOT" rev-parse --git-path hooks)" || fail "not a git repository: $REPO_ROOT"
case "$hooks_dir" in
  /*) ;;
  *) hooks_dir="$REPO_ROOT/$hooks_dir" ;;
esac

# --- preflight (no writes) -------------------------------------------------
[ -d "$hooks_dir" ] || fail "hooks directory not found: $hooks_dir"
[ ! -L "$hooks_dir" ] || fail "hooks directory is a symlink: $hooks_dir"
[ -w "$hooks_dir" ] || fail "hooks directory is not writable: $hooks_dir (no hooks were changed)"

if ! python3 "$SELF_DIR/check_tooltempest_lock.py" --repo-root "$REPO_ROOT"; then
  fail "the guard cannot be activated: the vendored file named by .tooltempest.lock must be materialized and match the lock first. See docs/adr/0025-tooltempest-lock-integrity-guard.md (Materialization procedure). No hooks were changed."
fi

STATES=()
for hook in "${HOOKS[@]}"; do
  src="$SOURCE_DIR/$hook"
  target="$hooks_dir/$hook"
  backup="$target$SUFFIX"
  [ -f "$src" ] || fail "versioned hook source not found: $src"
  for path in "$target" "$backup"; do
    [ ! -L "$path" ] || fail "refusing to touch a symlink: $path"
    if [ -e "$path" ] && [ ! -f "$path" ]; then
      fail "refusing to touch a non-regular file: $path"
    fi
  done
  if [ ! -e "$target" ]; then
    STATES+=("absent")
  elif cmp -s "$src" "$target"; then
    STATES+=("identical")
  elif [ -e "$backup" ] && ! cmp -s "$target" "$backup"; then
    aside="$backup.superseded-$STAMP"
    if [ -e "$aside" ] || [ -L "$aside" ]; then
      fail "cannot move the earlier backup $backup aside: $aside already exists; refusing to overwrite it (wait one second or move it away, then re-run). No hooks were changed."
    fi
    STATES+=("differs-aside")
  else
    STATES+=("differs")
  fi
done

pending=0
for state in "${STATES[@]}"; do
  [ "$state" = "identical" ] || pending=$((pending + 1))
done
if [ "$pending" -eq 0 ]; then
  echo "OK: hooks already installed; nothing changed."
  exit 0
fi

echo "Installing hooks into $hooks_dir"
echo "To restore a previous hook manually: cp -p <hook>$SUFFIX <hook>   (or delete the hook for Git's default behavior)"
for i in "${!HOOKS[@]}"; do
  case "${STATES[$i]}" in
    differs | differs-aside)
      echo "  cp -p '$hooks_dir/${HOOKS[$i]}$SUFFIX' '$hooks_dir/${HOOKS[$i]}'"
      ;;
  esac
  if [ "${STATES[$i]}" = "differs-aside" ]; then
    echo "The earlier backup of ${HOOKS[$i]} will be moved aside to: $hooks_dir/${HOOKS[$i]}$SUFFIX.superseded-$STAMP"
  fi
done

# --- stage new bodies (temp files only) ------------------------------------
TMPS=()
cleanup() {
  if [ "${#TMPS[@]}" -gt 0 ]; then
    rm -f "${TMPS[@]}"
  fi
}
trap cleanup EXIT

for i in "${!HOOKS[@]}"; do
  [ "${STATES[$i]}" = "identical" ] && continue
  tmp="$hooks_dir/.${HOOKS[$i]}.new.$$"
  TMPS+=("$tmp")
  cp "$SOURCE_DIR/${HOOKS[$i]}" "$tmp" || fail "could not stage ${HOOKS[$i]}; no hooks were changed"
  chmod 755 "$tmp" || fail "could not chmod the staged ${HOOKS[$i]}; no hooks were changed"
done

# --- backups (never overwrite, never delete) ------------------------------
for i in "${!HOOKS[@]}"; do
  case "${STATES[$i]}" in
    differs | differs-aside) ;;
    *) continue ;;
  esac
  target="$hooks_dir/${HOOKS[$i]}"
  backup="$target$SUFFIX"
  if [ "${STATES[$i]}" = "differs-aside" ]; then
    aside="$backup.superseded-$STAMP"
    mv -n "$backup" "$aside" || fail "could not move the earlier backup $backup aside; no hooks were changed"
    [ ! -e "$backup" ] || fail "could not move the earlier backup $backup aside (the name $aside was taken meanwhile); no hooks were changed"
  fi
  if [ ! -e "$backup" ]; then
    if ! cp -p "$target" "$backup" || ! cmp -s "$target" "$backup"; then
      rm -f "$backup"
      if [ "${STATES[$i]}" = "differs-aside" ]; then
        mv "$aside" "$backup" || echo "WARNING: the earlier backup of ${HOOKS[$i]} stays at $aside" >&2
      fi
      fail "could not create a verified backup of ${HOOKS[$i]}; no hooks were changed"
    fi
  fi
  if [ "${STATES[$i]}" = "differs-aside" ]; then
    MOVED_NOTE="$MOVED_NOTE  $aside"$'\n'
  fi
done

# --- replace, with rollback --------------------------------------------------
INSTALLED=()
rollback() {
  echo "ROLLBACK: restoring the previous hooks" >&2
  local n=${#INSTALLED[@]} j k hook target backup restore failed=0
  for ((j = 0; j < n; j++)); do
    hook="${INSTALLED[$j]}"
    target="$hooks_dir/$hook"
    backup="$target$SUFFIX"
    for k in "${!HOOKS[@]}"; do
      [ "${HOOKS[$k]}" = "$hook" ] || continue
      if [ "${STATES[$k]}" = "absent" ]; then
        rm -f "$target" || { echo "ROLLBACK FAILED for $hook: remove $target manually" >&2; failed=1; }
      else
        restore="$hooks_dir/.$hook.restore.$$"
        if cp -p "$backup" "$restore" && mv -f "$restore" "$target"; then
          echo "restored $hook from $backup" >&2
        else
          rm -f "$restore"
          echo "ROLLBACK FAILED for $hook: run: cp -p '$backup' '$target'" >&2
          failed=1
        fi
      fi
    done
  done
  return "$failed"
}

for i in "${!HOOKS[@]}"; do
  [ "${STATES[$i]}" = "identical" ] && continue
  hook="${HOOKS[$i]}"
  if ! mv -f "$hooks_dir/.$hook.new.$$" "$hooks_dir/$hook"; then
    if [ "${#INSTALLED[@]}" -eq 0 ]; then
      fail "could not install $hook; no hook was changed (backups kept)"
    elif rollback; then
      fail "could not install $hook; the hooks replaced before it were restored (backups kept)"
    else
      fail "could not install $hook; the rollback was incomplete, see the ROLLBACK FAILED lines above (backups kept)"
    fi
  fi
  INSTALLED+=("$hook")
done

echo "OK: lock integrity guard hooks installed and active in $hooks_dir."
exit 0
