# ramani: src/christianwhocodes/management/commands/setup.py
from pathlib import Path

from ... import PKG_NAME
from ...base import CwcCommand

LINE = f'command -v {PKG_NAME} >/dev/null 2>&1 && eval "$({PKG_NAME} init)"'


class Command(CwcCommand):
    help = f"Hook {PKG_NAME} into ~/.bashrc (safe to run twice)."

    def handle(self, *args, **options) -> None:
        bashrc = Path.home() / ".bashrc"
        content = bashrc.read_bytes() if bashrc.exists() else b""
        if LINE.encode() in content:
            self.stdout.write("Already set up. Nothing to do.")
            return

        # Bytes, so the existing file is never re-encoded or rewritten.
        gap = b"" if not content or content.endswith(b"\n") else b"\n"
        with bashrc.open("ab") as file:
            file.write(gap + f"\n# {PKG_NAME}\n{LINE}\n".encode())
        self.stdout.write(
            self.style.SUCCESS(
                f"Added {PKG_NAME} to {bashrc}. Now run: source ~/.bashrc"
            )
        )
