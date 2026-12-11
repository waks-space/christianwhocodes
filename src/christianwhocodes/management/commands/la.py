# ramani: src/christianwhocodes/management/commands/la.py
from ...base import CwcCommand


class Command(CwcCommand):
    help = "List everything in a folder, hidden files included (ls -a)."

    def add_arguments(self, parser) -> None:
        parser.add_argument("paths", nargs="*", help="Folders to list (default: .)")

    def handle(self, *args, **options) -> None:
        self.run_program(["ls", "-a", *options["paths"]])
