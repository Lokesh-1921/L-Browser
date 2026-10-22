#!/usr/bin/env python3
"""Invoked by gclient recurse in each Git checkout; refuses local modifications."""
import argparse
import ast
import subprocess
import sys
from pathlib import Path


def workspace_git_paths(checkout):
    """Read gclient's recorded paths as literal data; never evaluate DEPS/download."""
    checkout = Path(checkout).resolve()
    with (checkout / '.gclient_entries').open('rb') as stream:
        raw = stream.read(4 * 1024 * 1024 + 1)
    if len(raw) > 4 * 1024 * 1024:
        raise ValueError('Checkout inventory exceeds4MiB')
    tree = ast.parse(raw.decode('utf-8'))
    if (len(tree.body) != 1 or not isinstance(tree.body[0], ast.Assign) or
            len(tree.body[0].targets) != 1 or not isinstance(tree.body[0].targets[0], ast.Name) or
            tree.body[0].targets[0].id != 'entries'):
        raise ValueError('Unexpected checkout inventory structure')
    entries = ast.literal_eval(tree.body[0].value)
    if not isinstance(entries, dict) or 'src' not in entries:
        raise ValueError('Checkout inventory lacks the source root')
    paths = set()
    for name in entries:
        if (not isinstance(name, str) or Path(name).is_absolute() or '..' in Path(name).parts or
                not (name == 'src' or name.startswith('src/'))):
            raise ValueError('Checkout inventory path escapes the source workspace')
        path = (checkout / name).resolve()
        if checkout not in path.parents:
            raise ValueError('Checkout inventory contains a symlink escape')
        if (path / '.git').exists():
            paths.add(path)
    if checkout / 'src' not in paths:
        raise ValueError('Missing source Git repository')
    return sorted(paths)


def main(argv=(), cwd=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--allow-dependency-revision-changes', action='store_true',
                        help='Sync transition only: permit unstaged gitlink revision differences, never staged/file edits')
    args = parser.parse_args(argv)
    try:
        command = ["git", "status", "--porcelain"]
        if args.allow_dependency_revision_changes:
            staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True, cwd=cwd)
            if staged.strip():
                print(f"STOP: Staged source changes in {Path(cwd) if cwd else Path.cwd()}; preserve them.", file=sys.stderr)
                return 1
            command.append("--ignore-submodules=all")
        status = subprocess.check_output(command, text=True, cwd=cwd)
        if status.strip():
            print(f"STOP: Modified/untracked source files in {Path(cwd) if cwd else Path.cwd()}. Preserve and review them; no automatic reset.", file=sys.stderr)
            return 1
        return 0
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Cannot inspect dependency cleanliness: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
