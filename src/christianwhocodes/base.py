# ramani: src/christianwhocodes/base.py
"""The base class every CWC command builds on."""

import shutil
import subprocess
import sys
from collections.abc import Sequence
from importlib.metadata import version

from django.core.management.base import BaseCommand, CommandError

from . import PKG_NAME
from .platforms import Platform


class CwcCommand(BaseCommand):
    """A command with no Django project behind it, and a platform to hand."""

    requires_system_checks = ()
    requires_migrations_checks = False

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        # Set per instance: a class-level set would be a shared mutable default.
        self.suppressed_base_arguments = {"--settings", "--pythonpath", "--traceback"}

    @property
    def platform(self) -> Platform:
        return Platform.current()

    def get_version(self) -> str:
        return version(PKG_NAME)

    def run_program(self, args: Sequence[str]) -> None:
        """Run an external program, stopping with its exit code if it fails."""
        program = shutil.which(args[0])
        if program is None:
            raise CommandError(f"'{args[0]}' was not found on your PATH.")
        self.stdout.write(self.style.NOTICE(f"$ {' '.join(args)}"))
        sys.stdout.flush()
        if code := subprocess.run([program, *args[1:]], check=False).returncode:
            raise SystemExit(code)
