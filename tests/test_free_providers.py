import unittest
from unittest.mock import patch

import api_catalog
import api_client


class FreeProviderTests(unittest.TestCase):
    def test_only_free_providers_with_models_are_listed_and_first(self):
        providers = [
            {
                "slug": "regular-provider", "name": "Regular",
                "api_base_url": "https://regular.example/v1",
                "openai_compatible": True, "popular_models": ["model-a"],
            },
            {
                "slug": "blockrun-free", "name": "BlockRun",
                "api_base_url": "https://blockrun.ai/api/v1",
                "openai_compatible": True, "key_required": False,
            },
            {
                "slug": "kilo-free", "name": "Kilo",
                "api_base_url": "https://ai-gateway.kilo.ai/api/v1",
                "openai_compatible": True, "key_required": False,
            },
        ]
        data = {
            "providers": providers,
            "models_by_provider": {
                "regular-provider": ["model-a"],
                "blockrun-free": ["nvidia/nemotron-3.5-lightning"],
                "kilo-free": [],
            },
        }
        with patch("api_catalog.load_catalog", return_value=data):
            rows = api_catalog.search_providers("", 50)
        self.assertEqual(rows[0][1], "blockrun-free")
        self.assertIn("FREE", rows[0][0])
        self.assertNotIn("kilo-free", [slug for _, slug in rows])

    def test_ai_horde_response_is_extracted(self):
        response = {
            "choices": [{"message": {"content": "OK from Horde"}}]
        }
        with patch("api_client._post", return_value=response):
            answer = api_client.api_chat(
                "https://oai.aihorde.net/v1", "some-active-model", "",
                [{"role": "user", "content": "hello"}],
                provider="aihorde",
            )
        self.assertEqual(answer, "OK from Horde")


if __name__ == "__main__":
    unittest.main()
