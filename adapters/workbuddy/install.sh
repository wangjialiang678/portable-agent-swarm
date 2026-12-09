#!/usr/bin/env sh
set -eu

if [ "$#" -ne 1 ] || [ ! -d "$1" ]; then
    printf 'Usage: %s EXISTING_WORKSPACE\n' "$0" >&2
    exit 2
fi

adapter=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
workspace=$(CDPATH= cd -- "$1" && pwd -P)
source_config="$adapter/project/.codebuddy"
source_skill="$adapter/../../skills/portable-swarm"
target_config="$workspace/.codebuddy"
target_skill="$target_config/skills/portable-swarm"

if [ ! -f "$source_skill/SKILL.md" ]; then
    printf 'Shared Skill missing: %s\n' "$source_skill/SKILL.md" >&2
    exit 1
fi

for directory in "$target_config" "$target_config/commands" "$target_config/rules" "$target_config/skills" "$target_config/hooks"; do
    if [ -L "$directory" ] || { [ -e "$directory" ] && [ ! -d "$directory" ]; }; then
        printf 'Cannot install into: %s\n' "$directory" >&2
        exit 1
    fi
done

for item in commands/swarm.md rules/portable-swarm.md hooks/portable_swarm.py; do
    target_file="$target_config/$item"
    if [ -L "$target_file" ] || { [ -e "$target_file" ] && { [ ! -f "$target_file" ] || ! cmp -s "$source_config/$item" "$target_file"; }; }; then
        printf 'Existing project file differs: %s\n' "$target_file" >&2
        exit 1
    fi
done

if [ -L "$target_skill" ] || { [ -e "$target_skill" ] && {
    [ ! -d "$target_skill" ] ||
        ! diff -qr -x '__pycache__' -x '*.pyc' -x '*.pyo' "$source_skill" "$target_skill" >/dev/null
}; }; then
    printf 'Existing project Skill differs: %s\n' "$target_skill" >&2
    exit 1
fi

mkdir -p "$target_config/commands" "$target_config/rules" "$target_config/skills" "$target_config/hooks"
if [ ! -e "$target_skill" ]; then
    python3 - "$source_skill" "$target_skill" <<'PY'
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

source = Path(sys.argv[1])
target = Path(sys.argv[2])
with TemporaryDirectory(prefix=".portable-swarm-", dir=target.parent) as directory:
    staged = Path(directory) / target.name
    shutil.copytree(
        source,
        staged,
        symlinks=True,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
    )
    staged.rename(target)
PY
fi
for item in commands/swarm.md rules/portable-swarm.md hooks/portable_swarm.py; do
    if [ ! -e "$target_config/$item" ]; then
        cp -n "$source_config/$item" "$target_config/$item"
    fi
done

settings="$target_config/settings.local.json"
if [ -L "$settings" ] || { [ -e "$settings" ] && [ ! -f "$settings" ]; }; then
    printf 'WorkBuddy project hooks were not added to: %s\n' "$settings" >&2
else
    python3 - "$source_config/settings.local.json" "$settings" <<'PY'
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

source, target = map(Path, sys.argv[1:])
new_hooks = json.loads(source.read_text(encoding='utf-8'))['hooks']
try:
    current = target.read_text(encoding='utf-8') if target.exists() else '{}'
    settings = json.loads(current)
    hooks = settings.setdefault('hooks', {})
    changed = False
    for event, entries in new_hooks.items():
        existing = hooks.setdefault(event, [])
        if not isinstance(existing, list):
            raise ValueError(f'hooks.{event} is not an array')
        for entry in entries:
            if entry not in existing:
                existing.append(entry)
                changed = True
except (AttributeError, ValueError, OSError, TypeError) as error:
    print(f'WorkBuddy project hook settings left intact at {target}: {error}', file=sys.stderr)
else:
    if changed:
        with NamedTemporaryFile('w', encoding='utf-8', dir=target.parent, delete=False) as staged:
            if target.exists():
                os.fchmod(staged.fileno(), target.stat().st_mode & 0o777)
            staged.write(json.dumps(settings, ensure_ascii=False, indent=2) + '\n')
        temporary = Path(staged.name)
        try:
            latest = target.read_text(encoding='utf-8') if target.exists() else '{}'
            if latest != current:
                print(f'WorkBuddy project hook settings changed during install: {target}', file=sys.stderr)
            else:
                temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
PY
fi

printf 'WorkBuddy project adapter installed in %s\n' "$target_config"
