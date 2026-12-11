# ramani: src/christianwhocodes/management/commands/init.py
from ... import PKG_NAME
from ...base import CwcCommand
from ...shell import script


class Command(CwcCommand):
    help = f'Print the shell integration: eval "$({PKG_NAME} init)"'

    def handle(self, *args, **options) -> None:
        self.stdout.write(script(self.platform))
