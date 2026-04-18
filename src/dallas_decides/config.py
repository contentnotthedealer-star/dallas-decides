import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    domain: str = field(default_factory=lambda: os.getenv("SOCRATA_DOMAIN", "data.dallas.gov"))
    dataset_id: str = field(default_factory=lambda: os.getenv("SOCRATA_DATASET_ID", ""))
    app_token: str | None = field(default_factory=lambda: os.getenv("SOCRATA_APP_TOKEN"))
    data_dir: Path = field(
        default_factory=lambda: Path(os.getenv("DATA_DIR", "data"))
    )
    fetch_limit: int = field(
        default_factory=lambda: int(os.getenv("FETCH_LIMIT", "50000"))
    )

    def __post_init__(self):
        if not self.dataset_id:
            raise ValueError(
                "SOCRATA_DATASET_ID is required. "
                "Find it at https://data.dallas.gov — copy the ID from the dataset URL."
            )
        self.data_dir = Path(self.data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
