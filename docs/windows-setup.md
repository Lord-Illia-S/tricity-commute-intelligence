# Windows setup: Smart App Control blocks uv's Python

On Windows 11 with Smart App Control on, uv's own Python builds are unsigned and get blocked:
`os error 4551` / "An Application Control policy has blocked this file".

## Fix: build the venv from signed python.org Python

```powershell
winget install Python.Python.3.12
# reopen PowerShell, then in the repo root:
Remove-Item -Recurse -Force .venv -ErrorAction SilentlyContinue
py -3.12 -m venv .venv
[Environment]::SetEnvironmentVariable("UV_PYTHON_DOWNLOADS","never","User")
$env:UV_PYTHON_DOWNLOADS="never"
uv sync --python .venv\Scripts\python.exe
.venv\Scripts\python.exe --version
```

`UV_PYTHON_DOWNLOADS=never` stops uv from downloading its unsigned Python again.
In PyCharm, set the interpreter to `.venv\Scripts\python.exe`.

## Running tools

Use `uv run python -m <tool>` (for example `pytest`, `ruff`). For dbt:
`uv run python -c "from dbt.cli.main import cli; cli()" build --profiles-dir .`

See [uv issue #22869](https://github.com/astral-sh/uv/issues/22869).
