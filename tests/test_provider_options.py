"""Provider options are applied only to compatible wire formats."""

import sys
import unittest
from pathlib import Path

from pipecat.services.openai.realtime.events import SessionUpdateEvent

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "addons" / "pipecat_assist"))
from app import main
from app.config import FlowConfig, IntegrationConfig


class RealtimeSettingsTests(unittest.TestCase):
    def setUp(self):
        self.provider = IntegrationConfig(id="oa", name="Test", kind="openai", language="pl")
        self.flow = FlowConfig()

    def payload(self):
        session = main._session_properties(self.flow, None, integration=self.provider)
        event = SessionUpdateEvent(session=session)
        return event.model_dump(exclude_none=True)["session"]["audio"]["input"]

    def test_openrouter_omits_transcription_instead_of_sending_null(self):
        self.assertIn("transcription", self.payload())
        self.provider.realtime_transcription_enabled = False
        self.assertNotIn("transcription", self.payload())

    def test_model_specific_controls(self):
        self.provider.realtime_transcription_delay = "low"
        self.provider.transcription_languages = "pl, en"
        self.provider.transcription_keywords = "Pipecat, kuchnia, "
        self.provider.noise_reduction_strength = 0.0
        self.flow.noise_reduction = "near_field"
        self.assertEqual(main._noise_reduction(self.flow, self.provider).strength, 0)
        self.assertEqual(self.payload()["transcription"], {
            "model": "gpt-realtime-whisper", "delay": "low", "language": "pl",
        })
        self.provider.default_stt_model = "gpt-live-transcribe"
        self.assertEqual(self.payload()["transcription"], {
            "model": "gpt-live-transcribe", "languages": ["pl", "en"],
            "keywords": ["Pipecat", "kuchnia"],
        })
