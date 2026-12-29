# ramani: src/christianwhocodes/cli.py
"""Command-line entry point: Django's management system, wearing CWC colours."""

import io
import sys
from importlib.metadata import version

from django.core.management import ManagementUtility, get_commands
from django.core.management.base import BaseCommand
from django.core.management.color import supports_color
from django.utils.termcolors import make_style

from . import PKG_NAME
from .platforms import Platform
from .settings import configure
from .shell import SHELL_ONLY

BANNER = r"""
  ____  __        __   _____
 / ___| \ \      / /  / ____|
| |      \ \ /\ / /  | |
| |___    \ V  V /   | |____
 \____|    \_/\_/     \_____|
"""


class CwcUtility(ManagementUtility):
    """Show and run only CWC commands, never Django's own."""

    @staticmethod
    def _commands() -> dict[str, BaseCommand | str]:
        return {name: app for name, app in get_commands().items() if app == PKG_NAME}

    def main_help_text(self, commands_only: bool = False) -> str:
        names = sorted(self._commands())
        if commands_only:
            return "\n".join(names)

        banner, accent = BANNER, str
        if supports_color():
            accent = make_style(fg="cyan", opts=("bold",))
            banner = accent(BANNER)

        rows = []
        for name in names:
            summary = self.fetch_command(name).help
            rows.append(f"  {accent(name.ljust(14))}{summary}")

        return "\n".join(
            [
                banner,
                f"Type it once. Run it everywhere.  ({Platform.current()})",
                "",
                *rows,
                "",
                f"After `{PKG_NAME} setup`, also: {', '.join(SHELL_ONLY)}",
                f"'{self.prog_name} help <command>' tells you more.",
            ]
        )

    def fetch_command(self, subcommand: str) -> BaseCommand:
        if subcommand in SHELL_ONLY:
            sys.stderr.write(
                f"'{subcommand}' changes your shell, so it needs the integration.\n"
                f"Run '{self.prog_name} setup', then 'source ~/.bashrc'.\n"
            )
            sys.exit(1)
        if subcommand not in self._commands():
            sys.stderr.write(
                f"Unknown command: {subcommand!r}\n"
                f"Type '{self.prog_name} help' for usage.\n"
            )
            sys.exit(1)
        return super().fetch_command(subcommand)


def main() -> None:
    """Dispatch the CLI command."""
    # Git Bash `eval`s and captures our output, so never emit Windows CRLF.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8", newline="\n")

    args = sys.argv[1:]
    if args[:1] in (["-V"], ["--version"], ["version"]):
        print(version(PKG_NAME))
        return

    configure()
    CwcUtility([PKG_NAME, *args]).execute()
