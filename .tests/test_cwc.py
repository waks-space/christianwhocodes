# ramani: .tests/test_cwc.py
import zipfile

import pytest

from christianwhocodes.archive import zip_project
from christianwhocodes.platforms import Platform
from christianwhocodes.shell import SPACES, script


@pytest.mark.parametrize(
    ("system", "env", "expected"),
    [
        ("win32", {}, Platform.WINDOWS),
        ("linux", {}, Platform.LINUX),
        ("android", {}, Platform.TERMUX),
        ("linux", {"PREFIX": "/data/data/com.termux/files/usr"}, Platform.TERMUX),
    ],
)
def test_detects_platform(system, env, expected):
    assert Platform.current(system=system, env=env) is expected


def test_termux_falls_back_to_linux():
    assert Platform.TERMUX.pick(windows=1, linux=2) == 2


@pytest.mark.parametrize("platform", Platform)
def test_shell_script(platform):
    text = script(platform)
    assert "\r" not in text
    assert f"source {platform.venv_activate}" in text
    assert "cwc() {" in text
    for space in SPACES:
        assert f"alias {space}=" in text


def test_zip_skips_noise(tmp_path):
    project = tmp_path / "demo"
    for name in (
        "app.py",
        ".git/config",
        "__pycache__/a.pyc",
        ".venv/lib/site.py",
        "venv/lib/site.py",
        "node_modules/pkg/index.js",
        ".env",
        ".env.local",
        ".env.prod",
        "x.tmp",
    ):
        file = project / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("x")
    output = project / "demo.zip"  # inside the project, on purpose
    output.write_text("old")

    assert zip_project(project, output) == 1
    with zipfile.ZipFile(output) as archive:
        assert archive.namelist() == ["demo/app.py"]


def test_zip_respects_nested_gitignores_and_negations(tmp_path):
    project = tmp_path / "demo"
    project.mkdir()
    (project / ".gitignore").write_text(
        "*.ignored\n!keep.ignored\nprivate/\n", encoding="utf-8"
    )
    (project / "nested" / ".gitignore").parent.mkdir(parents=True)
    (project / "nested" / ".gitignore").write_text(
        "!local.ignored\nsecret.txt\n", encoding="utf-8"
    )
    for name in (
        "skip.ignored",
        "keep.ignored",
        "private/secret.txt",
        "nested/local.ignored",
        "nested/secret.txt",
        "nested/public.txt",
    ):
        file = project / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("x")

    output = tmp_path / "demo.zip"
    assert zip_project(project, output) == 5
    with zipfile.ZipFile(output) as archive:
        assert archive.namelist() == [
            "demo/.gitignore",
            "demo/keep.ignored",
            "demo/nested/.gitignore",
            "demo/nested/local.ignored",
            "demo/nested/public.txt",
        ]


def test_zip_includes_selected_default_and_gitignored_paths(tmp_path):
    project = tmp_path / "demo"
    project.mkdir()
    (project / ".gitignore").write_text(".env\nnode_modules/\n", encoding="utf-8")
    for name in (".env", "app.py", "node_modules/pkg/index.js"):
        file = project / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("x")

    output = tmp_path / "demo.zip"
    assert zip_project(project, output, include=(".env", "node_modules")) == 4
    with zipfile.ZipFile(output) as archive:
        assert archive.namelist() == [
            "demo/.env",
            "demo/.gitignore",
            "demo/app.py",
            "demo/node_modules/pkg/index.js",
        ]


def test_zip_includes_one_file_inside_an_ignored_folder(tmp_path):
    project = tmp_path / "demo"
    project.mkdir()
    (project / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
    for name in (
        "node_modules/pkg/package.json",
        "node_modules/other/package.json",
    ):
        file = project / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("x")

    output = tmp_path / "demo.zip"
    assert (
        zip_project(
            project,
            output,
            include=("node_modules/pkg/package.json",),
        )
        == 2
    )
    with zipfile.ZipFile(output) as archive:
        assert archive.namelist() == [
            "demo/.gitignore",
            "demo/node_modules/pkg/package.json",
        ]
