# ramani: src/christianwhocodes/platforms.py
"""The one place that knows how Windows, Linux and Termux differ."""

import os
import sys
from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path

__all__: list[str] = ["Platform"]


class Platform(StrEnum):
    """Where CWC is running, and what that changes.

    Examples::

        platform = Platform.current()
        platform.pick(windows="notepad", linux="nano")  # Termux follows Linux
    """

    WINDOWS = "windows"
    LINUX = "linux"
    TERMUX = "termux"

    @classmethod
    def current(
        cls, *, system: str | None = None, env: Mapping[str, str] | None = None
    ) -> "Platform":
        """Detect the platform; the arguments exist so tests can pretend."""
        system = sys.platform if system is None else system
        env = os.environ if env is None else env

        if system in ("win32", "cygwin", "msys"):
            return cls.WINDOWS
        if (
            system == "android"
            or "TERMUX_VERSION" in env
            or "com.termux" in env.get("PREFIX", "")
        ):
            return cls.TERMUX
        return cls.LINUX

    def pick[T](self, *, windows: T, linux: T, termux: T | None = None) -> T:
        """Return the value for this platform. Termux falls back to Linux."""
        if self is Platform.WINDOWS:
            return windows
        if self is Platform.TERMUX and termux is not None:
            return termux
        return linux

    @property
    def editors(self) -> tuple[str, ...]:
        """Editors to try, best first. Outside Windows, `$VISUAL`/`$EDITOR` win."""
        if self is Platform.WINDOWS:
            return ("notepad",)
        chosen = (os.environ.get("VISUAL"), os.environ.get("EDITOR"))
        return (*(editor for editor in chosen if editor), "nvim", "nano")

    @property
    def update_steps(self) -> tuple[tuple[str, ...], ...]:
        """Commands that show what can be upgraded, run in order."""
        upgradable = ("apt", "list", "--upgradable")
        return self.pick(
            windows=(("winget", "upgrade"),),
            linux=(("sudo", "apt", "update"), upgradable),
            termux=(("pkg", "update"), upgradable),
        )

    @property
    def venv_activate(self) -> str:
        """The script that activates `.venv` in Bash."""
        return self.pick(windows=".venv/Scripts/activate", linux=".venv/bin/activate")

    @property
    def repos_dir(self) -> Path:
        """Where repositories live. `$CWC_REPOS` overrides the default."""
        if override := os.environ.get("CWC_REPOS"):
            return Path(override).expanduser()
        if self is Platform.WINDOWS and Path("D:/").exists():
            return Path("D:/Repositories")
        folder = self.pick(windows="Repositories", linux="Repositories", termux="repos")
        return Path.home() / folder
