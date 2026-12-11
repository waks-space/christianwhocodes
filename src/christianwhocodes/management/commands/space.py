# ramani: src/christianwhocodes/management/commands/space.py
from django.core.management.base import CommandError

from ...base import CwcCommand


class Command(CwcCommand):
    help = "Create a repositories folder if needed, and print its path."

    def add_arguments(self, parser) -> None:
        parser.add_argument("name", help="Account or organisation, e.g. waks-space")

    def handle(self, *args, **options) -> None:
        name = options["name"]
        if name in ("", ".", "..") or "/" in name or "\\" in name:
            raise CommandError("name must be a single folder name.")

        path = self.platform.repos_dir / name
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            raise CommandError(f"Could not create {path}: {error}") from error
        # Plain and forward-slashed: the shell passes this straight to `cd`.
        self.stdout.write(path.as_posix())
