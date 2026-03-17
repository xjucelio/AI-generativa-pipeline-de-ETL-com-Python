from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _as_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(slots=True)
class Settings:
    openai_api_key: str | None
    openai_model: str
    api_base_url: str
    api_timeout: int
    mock_mode: bool
    input_csv: Path
    output_dir: Path
    load_to_api: bool

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            api_base_url=os.getenv(
                "SDW_API_BASE_URL",
                "https://sdw-2023-prd.up.railway.app",
            ).rstrip("/"),
            api_timeout=int(os.getenv("SDW_API_TIMEOUT", "30")),
            mock_mode=_as_bool(os.getenv("MOCK_MODE"), True),
            input_csv=Path(os.getenv("INPUT_CSV", "data/raw/clientes_ids.csv")),
            output_dir=Path(os.getenv("OUTPUT_DIR", "data/processed")),
            load_to_api=_as_bool(os.getenv("LOAD_TO_API"), False),
        )
