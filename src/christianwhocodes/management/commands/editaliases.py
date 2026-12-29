# ramani: src/christianwhocodes/management/commands/editaliases.py
import shutil
from pathlib import Path

from django.core.management.base import CommandError

from ...base import CwcCommand


class Command(CwcCommand):
    help = "Open ~/.bash_aliases in this platform's editor."

    def handle(self, *args, **options) -> None:
        editors = self.platform.editors
        editor = next((name for name in editors if shutil.which(name)), None)
        if editor is None:
            raise CommandError(f"No editor found. Tried: {', '.join(editors)}")
        self.run_program([editor, str(Path.home() / ".bash_aliases")])
