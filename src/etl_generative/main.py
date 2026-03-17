from __future__ import annotations

import argparse
import json

from etl_generative.config import Settings
from etl_generative.pipeline import run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Executa o pipeline ETL com enriquecimento por IA generativa."
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Força a execução em modo local com massa mock.",
    )
    parser.add_argument(
        "--load",
        action="store_true",
        help="Publica a notícia gerada de volta na API durante a etapa de load.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = Settings.from_env()

    if args.mock:
        settings.mock_mode = True
    if args.load:
        settings.load_to_api = True

    summary = run_pipeline(settings)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
