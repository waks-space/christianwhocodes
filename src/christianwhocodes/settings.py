# ramani: src/christianwhocodes/settings.py
"""The smallest Django setup that can run management commands."""

import django
from django.conf import settings

from . import PKG_NAME


def configure() -> None:
    """Configure Django in code, once.

    Done in code rather than through ``DJANGO_SETTINGS_MODULE`` so that running
    `christianwhocodes` inside a Django project never picks up that project's settings.
    """
    if not settings.configured:
        settings.configure(INSTALLED_APPS=[PKG_NAME], USE_TZ=True, LOGGING_CONFIG=None)
        django.setup()
