<!-- ramani: README.md -->
<h1 align="center">christianwhocodes</h1>

<p align="center">
  <strong>Type it once. Run it everywhere.</strong><br>
  My everyday shell habits, packaged for Windows (Git Bash), Linux and Termux.
</p>

<div align="center">

[![PyPI version](https://img.shields.io/pypi/v/christianwhocodes?color=006600&label=pypi)](https://pypi.org/project/christianwhocodes/)
[![Python 3.13+](https://img.shields.io/badge/python-3.13%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Django 6.1+](https://img.shields.io/badge/django-6.1%2B-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Built with uv](https://img.shields.io/badge/built%20with-uv-DE5FE9)](https://docs.astral.sh/uv/)
![MIT license](https://img.shields.io/badge/license-MIT-blue)

</div>

> This is a **personal** package. You are welcome to use it or borrow from it, but it follows my habits and my folder layout, and pull requests are not accepted.

## Quick start

```bash
uv tool install christianwhocodes
uv tool update-shell  # only if `christianwhocodes` or `cwc` is not found afterwards
cwc setup  # adds one line to ~/.bashrc
source ~/.bashrc
```

The package installs both `christianwhocodes` and `cwc` commands. `setup` adds
`eval "$(christianwhocodes init)"`. Run `cwc init` to read exactly
what that defines.

> [!IMPORTANT]
> If `~/.bash_aliases` or `~/.bashrc` already defines these names (especially a `zipproject()` function), delete the old definitions. Otherwise sourcing the file again is a Bash syntax error.

## What you get

| You type                       | Windows (Git Bash)                    | Linux                                   | Termux                             |
| ------------------------------ | ------------------------------------- | --------------------------------------- | ---------------------------------- |
| `editaliases`                  | Notepad                               | `$EDITOR`, nvim or nano                 | `$EDITOR`, nvim or nano            |
| `pkgupdate`                    | `winget upgrade`                      | `sudo apt update`, then list upgradable | `pkg update`, then list upgradable |
| `activatevenv`                 | `.venv/Scripts/activate`              | `.venv/bin/activate`                    | `.venv/bin/activate`               |
| `waks-space`, `treeolive-tech` | create the folder and `cd` into it    | same                                    | same                               |
| `zipproject [DIR] [NAME]`      | zip a project into the current folder | same                                    | same                               |
| `srcbash`, `la`                | `source ~/.bashrc`, `ls -a`           | same                                    | same                               |

Each of these also works as `cwc <name>` or `christianwhocodes <name>`, for
example `cwc la`.

Repository folders live in `D:/Repositories` on Windows (if there is a `D:` drive), `~/repos` on Termux, and `~/Repositories` otherwise. Set `CWC_REPOS` to put them somewhere else.

`zipproject` needs no `zip` program. It skips common generated files and folders,
all `.env*` files, and paths ignored by `.gitignore` files (including nested
ones). Add more patterns with `-x`:
`cwc zipproject . backup -x generated`.
Use `-i/--include PATH` to restore a project-relative file or folder despite
those automatic ignores; selecting a folder includes its contents. For example,
`cwc zipproject . backup -i .env -i node_modules`. An explicit `-x` still wins.

Run `cwc` for the command list and `cwc info` to see what it detected.

## Development

```bash
git clone https://github.com/waks-space/christianwhocodes.git
cd christianwhocodes
uv sync
uv run pre-commit install
uv run pytest
uv run cwc
```

### Django as a CLI

`christianwhocodes` has no website, database, `manage.py` or `argparse` wiring
of its own. It borrows Django's management command system, which gives argument
parsing, `--help`, colored output, clean errors and `call_command` for tests.
As a bonus, `uv tool install christianwhocodes` leaves Django in uv's cache for
the next project.

| Piece                  | Job                                                                       |
| ---------------------- | ------------------------------------------------------------------------- |
| `cli.py`               | The `christianwhocodes` and `cwc` console scripts; shows package commands |
| `settings.py`          | Configures Django in code, so a project's settings are never picked up    |
| `base.py`              | `CwcCommand`: no system checks, no project flags, access to the platform  |
| `platforms.py`         | `Platform`: the one place that knows how the systems differ               |
| `management/commands/` | One file per command; the filename is the command name                    |

To add a command, subclass `CwcCommand` in a new file under
`src/christianwhocodes/management/commands/`. Use
`self.platform.pick(windows=..., linux=..., termux=...)` where systems differ.
To get a short alias for it, add one line in `shell.py`.

## Releasing

Bump with `uv version --bump patch`, push to `main`, then run the **publish**
workflow from the Actions tab for `testpypi` or `pypi`. The one-time Trusted
Publishing setup is described at the top of
[the workflow](.github/workflows/publish.yml).

---

<p align="center">
  <em>"...but the people who know their God shall be strong and do exploits."</em><br>
  Daniel 11:32
</p>
