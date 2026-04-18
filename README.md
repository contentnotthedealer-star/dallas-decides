# Dallas Decides

Fetches Dallas City Council voting data from the [Dallas Open Data portal](https://data.dallas.gov) (Socrata API) and stores it locally as CSV or Parquet. A GitHub Actions workflow runs automatically every Monday to pull the latest week of votes.

## Setup

```bash
# Install (editable)
pip install uv
uv pip install -e ".[dev]"

# Configure
cp .env.example .env
# Edit .env — set SOCRATA_DATASET_ID at minimum
```

### Finding the dataset ID

1. Go to [data.dallas.gov](https://data.dallas.gov) and search for "City Council" or "votes"
2. Open the dataset — the ID is the last path segment of the URL, e.g. `abcd-1234`
3. Set `SOCRATA_DATASET_ID=abcd-1234` in your `.env`

Getting a [Socrata app token](https://data.dallas.gov/profile/app_tokens) is free and avoids rate-limiting.

## Usage

```bash
# Fetch the past 7 days (default)
dallas-decides fetch

# Fetch the full dataset
dallas-decides fetch --mode full

# Save as Parquet (cumulative, deduplicated)
dallas-decides fetch --format parquet
```

Data is written to `data/` (gitignored locally; committed by CI).

## GitHub Actions

The workflow at [`.github/workflows/weekly_fetch.yml`](.github/workflows/weekly_fetch.yml) runs every Monday at 06:00 UTC.

Required GitHub configuration:

| Type | Name | Value |
|------|------|-------|
| Secret | `SOCRATA_APP_TOKEN` | Your Socrata app token |
| Variable | `SOCRATA_DATASET_ID` | Dataset ID from the portal |
| Variable | `SOCRATA_DOMAIN` | `data.dallas.gov` (default) |

You can also trigger a manual run from the **Actions** tab with a choice of `weekly` or `full` fetch mode.

## Development

```bash
pytest          # run tests
ruff check .    # lint
ruff format .   # format
```

## Project structure

```
src/dallas_decides/
  config.py     — env-based configuration
  fetcher.py    — Socrata API client
  storage.py    — CSV / Parquet persistence
  cli.py        — `dallas-decides` CLI entry point
tests/
  test_fetcher.py
  test_storage.py
.github/workflows/
  weekly_fetch.yml
```
