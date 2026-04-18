import logging
from datetime import date, timedelta

import pandas as pd
from sodapy import Socrata

from .config import Config

logger = logging.getLogger(__name__)


class CouncilVoteFetcher:
    """Fetches Dallas City Council vote records from the Socrata Open Data API."""

    def __init__(self, config: Config):
        self.config = config
        self._client = Socrata(
            config.domain,
            config.app_token,
            timeout=30,
        )

    def fetch_all(self) -> pd.DataFrame:
        """Fetch the full dataset."""
        logger.info("Fetching all records from dataset %s", self.config.dataset_id)
        results = self._client.get(self.config.dataset_id, limit=self.config.fetch_limit)
        df = pd.DataFrame.from_records(results)
        logger.info("Fetched %d records", len(df))
        return df

    def fetch_since(self, since: date, date_column: str = "meeting_date") -> pd.DataFrame:
        """Fetch records updated on or after `since` date."""
        since_str = since.isoformat()
        where = f"{date_column} >= '{since_str}'"
        logger.info("Fetching records where %s", where)
        results = self._client.get(
            self.config.dataset_id,
            where=where,
            limit=self.config.fetch_limit,
        )
        df = pd.DataFrame.from_records(results)
        logger.info("Fetched %d records since %s", len(df), since_str)
        return df

    def fetch_last_week(self, date_column: str = "meeting_date") -> pd.DataFrame:
        """Fetch records from the past 7 days."""
        since = date.today() - timedelta(days=7)
        return self.fetch_since(since, date_column=date_column)

    def close(self):
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
