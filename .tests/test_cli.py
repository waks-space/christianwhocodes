# ramani: .tests/test_cli.py
import zipfile
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from christianwhocodes.settings import configure

configure()


def test_space_creates_and_prints(tmp_path, monkeypatch):
    monkeypatch.setenv("CWC_REPOS", str(tmp_path))
    out = StringIO()
    call_command("space", "waks-space", stdout=out)
    assert out.getvalue().strip() == (tmp_path / "waks-space").as_posix()
    assert (tmp_path / "waks-space").is_dir()


def test_space_rejects_paths():
    with pytest.raises(CommandError):
        call_command("space", "../oops")


def test_zipproject_include_option(tmp_path, monkeypatch):
    project = tmp_path / "demo"
    project.mkdir()
    (project / ".gitignore").write_text(".env\n", encoding="utf-8")
    (project / ".env").write_text("secret", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    call_command("zipproject", str(project), "backup", "--include", ".env")

    with zipfile.ZipFile(tmp_path / "backup.zip") as archive:
        assert archive.namelist() == ["demo/.env", "demo/.gitignore"]
