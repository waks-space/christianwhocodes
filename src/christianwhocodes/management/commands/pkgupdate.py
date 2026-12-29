# ramani: src/christianwhocodes/management/commands/pkgupdate.py
from ...base import CwcCommand


class Command(CwcCommand):
    help = "Show what your system package manager can upgrade."

    def handle(self, *args, **options) -> None:
        for step in self.platform.update_steps:
            self.run_program(step)
