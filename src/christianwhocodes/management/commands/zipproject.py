# ramani: src/christianwhocodes/management/commands/zipproject.py
from pathlib import Path

from django.core.management.base import CommandError

from ... import PKG_NAME
from ...archive import EXCLUDES, zip_project
from ...base import CwcCommand


class Command(CwcCommand):
    help = "Zip a project into the current folder, minus the noise."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "directory", nargs="?", default=".", help="Folder to archive (default: .)"
        )
        parser.add_argument(
            "name", nargs="?", help="Archive name (default: the folder's name)"
        )
        parser.add_argument(
            "-x",
            "--exclude",
            action="append",
            default=[],
            metavar="PATTERN",
            help=f"Also skip this name; repeatable. Defaults: {', '.join(EXCLUDES)}",
        )
        parser.add_argument(
            "-i",
            "--include",
            action="append",
            default=[],
            metavar="PATH",
            help="Include this project-relative file or folder despite automatic ignores; repeatable. --exclude still wins.",
        )

    def handle(self, *args, **options) -> None:
        if options["directory"] == "help":
            self.print_help(PKG_NAME, "zipproject")
            return

        directory = Path(options["directory"]).expanduser().resolve()
        if not directory.is_dir():
            raise CommandError(f"Directory does not exist: {directory}")

        name = options["name"]
        name = (directory.name if name is None else name).removesuffix(".zip")
        if not name:
            raise CommandError("ZIP filename cannot be empty.")

        includes = []
        for value in options["include"]:
            path = Path(value).expanduser()
            if path.is_absolute():
                raise CommandError(f"Include path must be project-relative: {value}")
            target = (directory / path).resolve()
            try:
                relative = target.relative_to(directory)
            except ValueError as error:
                raise CommandError(
                    f"Include path must stay inside the project: {value}"
                ) from error
            if not target.exists():
                raise CommandError(f"Include path does not exist: {value}")
            includes.append("" if relative == Path(".") else relative.as_posix())

        output = Path.cwd() / f"{name}.zip"
        try:
            count = zip_project(directory, output, options["exclude"], include=includes)
        except OSError as error:
            raise CommandError(f"Could not create {output}: {error}") from error
        self.stdout.write(self.style.SUCCESS(f"📦 {count} files → {output}"))
