from datetime import date
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from dallas_decides.config import Config
from dallas_decides.fetcher import CouncilVoteFetcher


@pytest.fixture
def config(tmp_path):
    return Config(
        domain="data.dallas.gov",
        dataset_id="test-dataset-id",
        app_token=None,
        data_dir=tmp_path,
        fetch_limit=100,
    )


@pytest.fixture
def mock_rows():
    return [
        {"meeting_date": "2026-04-14", "council_member": "Member A", "vote": "Yes", "item": "Item 1"},
        {"meeting_date": "2026-04-14", "council_member": "Member B", "vote": "No",  "item": "Item 1"},
    ]


def test_fetch_all_returns_dataframe(config, mock_rows):
    with patch("dallas_decides.fetcher.Socrata") as MockSocrata:
        client = MockSocrata.return_value
        client.get.return_value = mock_rows

        with CouncilVoteFetcher(config) as fetcher:
            df = fetcher.fetch_all()

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    client.get.assert_called_once_with(config.dataset_id, limit=config.fetch_limit)


def test_fetch_since_adds_where_clause(config, mock_rows):
    with patch("dallas_decides.fetcher.Socrata") as MockSocrata:
        client = MockSocrata.return_value
        client.get.return_value = mock_rows

        with CouncilVoteFetcher(config) as fetcher:
            df = fetcher.fetch_since(date(2026, 4, 10))

    call_kwargs = client.get.call_args.kwargs
    assert "where" in call_kwargs
    assert "2026-04-10" in call_kwargs["where"]
    assert len(df) == 2


def test_fetch_last_week_uses_recent_date(config, mock_rows):
    with patch("dallas_decides.fetcher.Socrata") as MockSocrata:
        client = MockSocrata.return_value
        client.get.return_value = mock_rows

        with CouncilVoteFetcher(config) as fetcher:
            df = fetcher.fetch_last_week()

    call_kwargs = client.get.call_args.kwargs
    assert "where" in call_kwargs
    assert len(df) == 2
