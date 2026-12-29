# ramani: src/christianwhocodes/archive.py
"""Zip a project without the noise. Pure Python, so no `zip` binary is needed."""

import os
import tempfile
import zipfile
from collections.abc import Sequence
from fnmatch import fnmatch
from pathlib import Path

from pathspec import GitIgnoreSpec

EXCLUDES: tuple[str, ...] = (
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "ENV",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    ".nox",
    ".idea",
    ".vscode",
    "dist",
    "build",
    "coverage",
    "htmlcov",
    ".env*",
    "*.py[cod]",
    "*.tmp",
    "*.log",
    ".coverage",
    ".DS_Store",
    "Thumbs.db",
)


def zip_project(
    directory: Path,
    output: Path,
    extra: Sequence[str] = (),
    include: Sequence[str] = (),
) -> int:
    """Zip `directory` into `output` and return the number of files added.

    Paths in the archive start at the project folder's name. Names matching
    `EXCLUDES` or `extra`, and paths ignored by any `.gitignore`, are skipped
    unless explicitly selected by `include`. Extra exclusions take precedence.
    An existing archive is replaced only once the new one is complete.
    """
    directory, output = directory.resolve(), output.resolve()

    def matches(name: str, patterns: Sequence[str]) -> bool:
        return any(fnmatch(name, pattern) for pattern in patterns)

    def selected(relative: str) -> bool:
        return any(
            not path or relative == path or relative.startswith(f"{path}/")
            for path in include
        )

    def includes_child(relative: str) -> bool:
        return any(path.startswith(f"{relative}/") for path in include)

    def selective_parent(relative: str, parents: set[str]) -> bool:
        return any(
            relative == parent or relative.startswith(f"{parent}/")
            for parent in parents
        )

    def ignored(
        relative: str, is_dir: bool, rules: list[tuple[str, GitIgnoreSpec]]
    ) -> bool:
        verdict = False
        for base, spec in rules:
            local = relative[len(base) + 1 :] if base else relative
            result = spec.check_file(f"{local}/" if is_dir else local)
            if result.include is not None:
                verdict = result.include
        return verdict

    handle, temp_name = tempfile.mkstemp(dir=output.parent, suffix=".tmp")
    os.close(handle)
    temp = Path(temp_name)
    skip = {output, temp}
    rules_by_dir: dict[str, list[tuple[str, GitIgnoreSpec]]] = {}
    selective_dirs: set[str] = set()
    count = 0
    try:
        with zipfile.ZipFile(
            temp, "w", zipfile.ZIP_DEFLATED, strict_timestamps=False
        ) as archive:
            for root, dirs, files in os.walk(directory):
                relative_root = Path(root).relative_to(directory).as_posix()
                relative_root = "" if relative_root == "." else relative_root
                parent = relative_root.rpartition("/")[0]
                rules = list(rules_by_dir.get(parent, ()))
                ignore_file = Path(root, ".gitignore")
                try:
                    lines = ignore_file.read_text(
                        encoding="utf-8", errors="replace"
                    ).splitlines()
                except FileNotFoundError:
                    pass
                else:
                    rules.append((relative_root, GitIgnoreSpec.from_lines(lines)))
                rules_by_dir[relative_root] = rules

                kept_dirs = []
                for name in dirs:
                    relative = f"{relative_root}/{name}".lstrip("/")
                    if matches(name, extra):
                        continue
                    is_selected = selected(relative)
                    is_include_parent = includes_child(relative)
                    in_selective_parent = selective_parent(
                        relative_root, selective_dirs
                    )
                    if in_selective_parent:
                        if is_selected or is_include_parent:
                            kept_dirs.append(name)
                        continue
                    if is_selected or is_include_parent:
                        if is_include_parent and (
                            matches(name, EXCLUDES) or ignored(relative, True, rules)
                        ):
                            selective_dirs.add(relative)
                        kept_dirs.append(name)
                    elif not matches(name, EXCLUDES) and not ignored(
                        relative, True, rules
                    ):
                        kept_dirs.append(name)
                dirs[:] = sorted(kept_dirs)
                for name in sorted(files):
                    relative = f"{relative_root}/{name}".lstrip("/")
                    if matches(name, extra):
                        continue
                    if not selected(relative) and (
                        selective_parent(relative_root, selective_dirs)
                        or matches(name, EXCLUDES)
                        or ignored(relative, False, rules)
                    ):
                        continue
                    path = Path(root, name)
                    if path in skip or not path.is_file():
                        continue
                    archive.write(path, path.relative_to(directory.parent))
                    count += 1
        temp.replace(output)
    finally:
        temp.unlink(missing_ok=True)
    return count
