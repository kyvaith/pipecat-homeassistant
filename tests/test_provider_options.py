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

    def test_tts_picker_omits_transcription_and_translation_models(self):
        for model in ("gpt-realtime-2.1-mini", "gpt-4o-mini-tts"):
            self.assertTrue(main._filter_openai_model(model, "tts"))
        for model in ("gpt-realtime-whisper", "gpt-realtime-translate", "gpt-transcribe"):
            self.assertFalse(main._filter_openai_model(model, "tts"))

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


class ProviderServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_composed_options_reach_pipecat(self):
        from tests.test_runtime_upgrade import composed
        config, flow, _ = composed("soniox", "stt", soniox_echo_cancellation=True,
                                  soniox_reconnect=True, soniox_diarization=True)
        stt = main._build_stt_service(config, flow)
        self.addAsyncCleanup(stt.cleanup)
        self.assertTrue(stt.settings.enable_echo_cancellation)
        self.assertTrue(stt.settings.enable_speaker_diarization)
        self.assertTrue(stt.settings.enable_reconnect)
        self.assertTrue(stt.settings.enable_agent_text_input)
        config, flow, _ = composed("deepgram", "stt", deepgram_redact_usage=True)
        nova = main._build_stt_service(config, flow)
        self.addAsyncCleanup(nova.cleanup)
        self.assertTrue(nova.settings.redact_usage)
        config, flow, provider = composed("cartesia", "tts", cartesia_accent="british",
            cartesia_normalization="en-GB", cartesia_pronunciation_dict_id="home")
        tts = main._build_tts_service(config, flow)
        self.addAsyncCleanup(tts.cleanup)
        for key, value in main._cartesia_options(provider).items():
            self.assertEqual(getattr(tts.settings, key), value)

    async def test_openai_realtime_tts_composed_and_ha(self):
        import json
        from websockets.asyncio.server import serve
        from pipecat.services.openai.tts import OpenAIRealtimeTTSService
        from tests.test_runtime_upgrade import composed

        seen = []

        async def server(ws):
            seen.extend([json.loads(await ws.recv()), json.loads(await ws.recv())])
            await ws.send(json.dumps({"type": "response.output_audio.delta", "delta": "AQACAA=="}))
            await ws.send(json.dumps({"type": "response.done", "response": {"status": "completed"}}))

        async with serve(server, "127.0.0.1", 0) as listener:
            port = listener.sockets[0].getsockname()[1]
            config, flow, provider = composed("openai_cloud", "tts", default_voice="marin",
                base_url=f"http://127.0.0.1:{port}/v1", default_tts_model="gpt-realtime-2.1-mini")
            service = main._build_tts_service(config, flow)
            self.addAsyncCleanup(service.cleanup)
            self.assertIsInstance(service, OpenAIRealtimeTTSService)
            audio, mime, _ = await main._synthesize_tts_audio(
                config=config, flow=flow, text="Hello", payload={})
            self.assertEqual(audio[:4], b"RIFF")
            self.assertEqual(audio[-4:], bytes([1, 0, 2, 0]))
            self.assertEqual(mime, "audio/wav")
            self.assertEqual(seen[0]["type"], "session.update")
            self.assertEqual(seen[1]["response"]["input"][0]["content"][0]["text"], "Hello")
