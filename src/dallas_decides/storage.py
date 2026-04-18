import logging
from datetime import date
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def save_csv(df: pd.DataFrame, data_dir: Path, label: str | None = None) -> Path:
    """Write `df` to a timestamped CSV in `data_dir`. Returns the path written."""
    tag = label or date.today().isoformat()
    path = data_dir / f"council_votes_{tag}.csv"
    df.to_csv(path, index=False)
    logger.info("Saved %d rows to %s", len(df), path)
    return path


def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def upsert_parquet(df: pd.DataFrame, data_dir: Path, filename: str = "council_votes.parquet") -> Path:
    """Merge `df` into a cumulative Parquet file, deduplicating on all columns."""
    path = data_dir / filename
    if path.exists():
        existing = pd.read_parquet(path)
        combined = pd.concat([existing, df], ignore_index=True).drop_duplicates()
        logger.info(
            "Merged %d new rows into %d existing (total %d)",
            len(df),
            len(existing),
            len(combined),
        )
    else:
        combined = df
        logger.info("Creating new parquet with %d rows", len(combined))
    combined.to_parquet(path, index=False)
    return path
