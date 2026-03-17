import unittest
from pathlib import Path

from etl_generative.config import Settings
from etl_generative.pipeline import run_pipeline


class PipelineTestCase(unittest.TestCase):
    def test_pipeline_generates_output(self) -> None:
        output_dir = Path("data/test-output")
        settings = Settings(
            openai_api_key=None,
            openai_model="gpt-4o-mini",
            api_base_url="https://example.com",
            api_timeout=30,
            mock_mode=True,
            input_csv=Path("data/raw/clientes_ids.csv"),
            output_dir=output_dir,
            load_to_api=False,
        )

        summary = run_pipeline(settings)

        self.assertEqual(summary["processed_customers"], 3)
        self.assertTrue((output_dir / "enriched_customers.json").exists())
        self.assertTrue((output_dir / "enriched_customers.jsonl").exists())
        self.assertTrue((output_dir / "run_summary.json").exists())


if __name__ == "__main__":
    unittest.main()
