Welcome to your new dbt project!

### Using the starter project

Try running the following commands:
- dbt run
- dbt test

## Targets
explanation
`profiles.yml` has two targets. Run all commands from `transform/tci`.

### dev (default, no keys needed)

Uses `data/tci.duckdb`, a copy of the sample fixture. Never point dbt at the fixture itself, because dbt writes into its database.

```bash
mkdir -p ../../data
cp ../../test/fixtures/tci_sample.duckdb ../../data/tci.duckdb
uv run dbt build --profiles-dir .
```

The static models also read GTFS CSVs from `data/static/<city>/<date>/`. Get them with `uv run ingestion/download_static_gtfs.py` from the repo root.

### prod (reads from R2)

Writes to its own file, `data/tci_prod.duckdb`, so it never touches your dev data. It needs `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_ENDPOINT` and `R2_BUCKET` set in your shell (see `.env.example`). dbt doesn't read `.env` by itself, and keys never go into git.

Load `.env`:

- Linux/Mac: `set -a; source ../../.env; set +a`
- Windows PowerShell:
  `Get-Content ..\..\.env | ForEach-Object { if ($_ -match '^([^#=]+)=(.*)$') { Set-Item "env:$($matches[1])" $matches[2] } }`

Then check the connection and build:

```bash
uv run dbt debug --profiles-dir . --target prod
uv run dbt build --profiles-dir . --target prod
```

On Windows with Smart App Control, use `uv run python -c "from dbt.cli.main import cli; cli()"` in place of `uv run dbt` (see `docs/windows-setup.md`).

### Resources:
- Learn more about dbt [in the docs](https://docs.getdbt.com/docs/introduction)
- Check out [Discourse](https://discourse.getdbt.com/) for commonly asked questions and answers
- Join the [chat](https://community.getdbt.com/) on Slack for live discussions and support
- Find [dbt events](https://events.getdbt.com) near you
- Check out [the blog](https://blog.getdbt.com/) for the latest news on dbt's development and best practices
