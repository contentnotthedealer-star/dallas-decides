import pandas as pd
import pytest

from dallas_decides.storage import save_csv, upsert_parquet


@pytest.fixture
def sample_df():
    return pd.DataFrame([
        {"meeting_date": "2026-04-14", "council_member": "Member A", "vote": "Yes"},
        {"meeting_date": "2026-04-14", "council_member": "Member B", "vote": "No"},
    ])


def test_save_csv_creates_file(tmp_path, sample_df):
    path = save_csv(sample_df, tmp_path, label="test")
    assert path.exists()
    loaded = pd.read_csv(path)
    assert len(loaded) == 2


def test_upsert_parquet_creates_new(tmp_path, sample_df):
    path = upsert_parquet(sample_df, tmp_path)
    assert path.exists()
    loaded = pd.read_parquet(path)
    assert len(loaded) == 2


def test_upsert_parquet_deduplicates(tmp_path, sample_df):
    upsert_parquet(sample_df, tmp_path)
    # Upsert same data again — should not grow
    path = upsert_parquet(sample_df, tmp_path)
    loaded = pd.read_parquet(path)
    assert len(loaded) == 2


def test_upsert_parquet_appends_new_rows(tmp_path, sample_df):
    upsert_parquet(sample_df, tmp_path)
    new_row = pd.DataFrame([{"meeting_date": "2026-04-21", "council_member": "Member C", "vote": "Yes"}])
    path = upsert_parquet(new_row, tmp_path)
    loaded = pd.read_parquet(path)
    assert len(loaded) == 3
