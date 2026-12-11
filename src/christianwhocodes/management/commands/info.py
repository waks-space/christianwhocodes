# ramani: src/christianwhocodes/management/commands/info.py
from ... import PKG_NAME
from ...base import CwcCommand


class Command(CwcCommand):
    help = f"Show what {PKG_NAME} has detected about this machine."

    def handle(self, *args, **options) -> None:
        platform = self.platform
        for label, value in (
            ("version", self.get_version()),
            ("platform", platform),
            ("repositories", platform.repos_dir),
            ("editor", platform.editors[0]),
            ("venv", platform.venv_activate),
        ):
            self.stdout.write(f"{self.style.MIGRATE_LABEL(label.ljust(14))}{value}")
