"""Both search adapters must get a fresh reference time for relative dates."""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "addons/pipecat_assist"))

from app import web_search_tool as search


class SearchTimeTests(unittest.IsolatedAsyncioTestCase):
    async def test_clock_is_read_on_each_provider_request(self):
        create = AsyncMock(return_value=SimpleNamespace(output_text="yes"))
        response = MagicMock()
        response.json.return_value = {"candidates": [{"content": {"parts": [{"text": "yes"}]}}]}
        post = AsyncMock(return_value=response)
        with (
            patch.object(search, "local_time_context", side_effect=["Before midnight.", "After midnight."]),
            patch.object(search, "AsyncOpenAI") as openai,
            patch.object(search.httpx, "AsyncClient") as http,
        ):
            openai.return_value.responses.create = create
            http.return_value.__aenter__.return_value.post = post
            await search.run_openai_web_search("test", "model", "  Today?  ")
            await search.run_gemini_web_search("test", "model", "  Today?  ")
        first = create.await_args.kwargs["input"]
        second = post.await_args.kwargs["json"]["contents"][0]["parts"][0]["text"]
        self.assertTrue(first.startswith("Before midnight."))
        self.assertTrue(first.endswith("Question: Today?"))
        self.assertEqual(first.replace("Before", "After"), second)
