# ramani: src/christianwhocodes/shell.py
"""The Bash code behind `christianwhocodes init`.

A program cannot `cd` or `source` on behalf of the shell that started it, so
those live in the shell as aliases, and everything else calls back into CWC.
A shell function wraps the program, so `cwc srcbash` works like `srcbash`.
Short names are aliases, which safely override older functions of the same name.
"""

from shlex import quote

from . import PKG_NAME
from .platforms import Platform

# One alias per GitHub account or organisation folder.
SPACES: tuple[str, ...] = ("waks-space", "treeolive-tech")

# These change the shell itself, so a program alone cannot run them.
SHELL_ONLY: tuple[str, ...] = ("srcbash", "activatevenv", *SPACES)


def script(platform: Platform) -> str:
    """Return the shell integration for `platform`."""
    aliases = {
        "editaliases": f"{PKG_NAME} editaliases",
        "srcbash": "source ~/.bashrc",
        "pkgupdate": f"{PKG_NAME} pkgupdate",
        "la": "ls -a",
        "activatevenv": f"source {platform.venv_activate}",
        "zipproject": f"{PKG_NAME} zipproject",
        **{space: f"__waks_cd {space}" for space in SPACES},
    }
    lines = [
        f"# {PKG_NAME} shell integration ({platform})",
        "__waks_cd() {",
        "    local dir",
        f'    dir="$(command {PKG_NAME} space "$1")" && cd "$dir"',
        "}",
        f"{PKG_NAME}() {{",
        '    case "${1:-}" in',
        "        (srcbash) source ~/.bashrc ;;",
        f"        (activatevenv) source {platform.venv_activate} ;;",
        f'        ({"|".join(SPACES)}) __waks_cd "$1" ;;',
        f'        (*) command {PKG_NAME} "$@" ;;',
        "    esac",
        "}",
        f'cwc() {{ {PKG_NAME} "$@"; }}',
        *(f"alias {name}={quote(command)}" for name, command in aliases.items()),
    ]
    return "\n".join(lines)
