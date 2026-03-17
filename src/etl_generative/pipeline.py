from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from etl_generative.clients import (
    ApiNewsLoader,
    MockCustomerAPIClient,
    MockMessageGenerator,
    NoOpLoader,
    OpenAIMessageGenerator,
    SantanderDevWeekAPIClient,
)
from etl_generative.config import Settings
from etl_generative.io_utils import ensure_directory, read_customer_ids, write_json, write_jsonl
from etl_generative.models import Customer, NewsItem


def build_dependencies(settings: Settings) -> tuple[object, object, object]:
    if settings.mock_mode:
        extractor = MockCustomerAPIClient(Path("data/mock/customers.json"))
        generator = MockMessageGenerator()
        loader = NoOpLoader()
        return extractor, generator, loader

    extractor = SantanderDevWeekAPIClient(settings.api_base_url, settings.api_timeout)
    if not settings.openai_api_key:
        raise ValueError(
            "OPENAI_API_KEY é obrigatória quando MOCK_MODE=false."
        )
    generator = OpenAIMessageGenerator(settings.openai_api_key, settings.openai_model)
    loader = (
        ApiNewsLoader(settings.api_base_url, settings.api_timeout)
        if settings.load_to_api
        else NoOpLoader()
    )
    return extractor, generator, loader


def run_pipeline(settings: Settings) -> dict[str, object]:
    extractor, generator, loader = build_dependencies(settings)
    customer_ids = read_customer_ids(settings.input_csv)

    enriched_customers: list[Customer] = []
    for customer_id in customer_ids:
        customer = extractor.get_customer(customer_id)
        message = generator.generate_message(customer)
        customer.news.append(NewsItem(icon="https://dio.me/news.png", description=message))
        loader.publish(customer)
        enriched_customers.append(customer)

    ensure_directory(settings.output_dir)
    write_json(
        settings.output_dir / "enriched_customers.json",
        [customer.to_dict() for customer in enriched_customers],
    )
    write_jsonl(
        settings.output_dir / "enriched_customers.jsonl",
        [customer.to_dict() for customer in enriched_customers],
    )

    summary = {
        "processed_customers": len(enriched_customers),
        "customer_ids": customer_ids,
        "mock_mode": settings.mock_mode,
        "output_files": [
            str(settings.output_dir / "enriched_customers.json"),
            str(settings.output_dir / "enriched_customers.jsonl"),
        ],
    }
    write_json(settings.output_dir / "run_summary.json", summary)
    return summary
