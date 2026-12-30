import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "addons" / "pipecat_assist"))
from app.config import ConfigStore


class ElevenLabsMigrationTests(unittest.TestCase):
    def test_retired_defaults_are_replaced_without_touching_custom_voices(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ConfigStore(Path(tmp) / "config.json")
            config = store.load()
            voice = config.integration("elevenlabs")
            voice.default_voice = "Xb7hH8MSUJpSbSDYk0k2"
            config.integrations.append(voice.model_copy(update={"id": "second"}))
            config.integrations.append(voice.model_copy(update={
                "id": "personal", "default_voice": "custom"
            }))
            store.save(config)
            for _ in range(2):
                updated = store.load()
                for key in ("elevenlabs", "second"):
                    self.assertEqual(updated.integration(key).default_voice, "BFd5oBc2DDna33pSi4Gf")
                self.assertEqual(updated.integration("personal").default_voice, "custom")
