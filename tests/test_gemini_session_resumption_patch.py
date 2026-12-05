"""Integration tests for the patch against Pipecat 1.14.0 with fake I/O only.

Run them in an isolated environment containing Pipecat 1.14.0 and the patch
applied to its installed llm.py. No API client is created or contacted.
"""

from __future__ import annotations

import asyncio
import time
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

try:
    import pipecat.services.google.gemini_live.llm as gemini_llm
    from google.genai.errors import APIError
except ImportError:
    gemini_llm = None
    APIError = None


@unittest.skipIf(gemini_llm is None, "requires Pipecat 1.14.0 test environment")
class GeminiConnectionHandlerPatchTests(unittest.IsolatedAsyncioTestCase):
    def make_service(self, *, handle: str | None, service_type=None):
        service_type = service_type or gemini_llm.GeminiLiveLLMService
        service = service_type.__new__(service_type)
        service._settings = SimpleNamespace(model="gemini-3.1-flash-live-preview")
        service._session_resumption_handle = handle
        service._disconnecting = False
        service._ready_for_realtime_input = True
        service._consecutive_failures = 0
        service._connection_task = None
        return service

    async def test_expired_handshake_clears_handle_and_schedules_fresh_task(self):
        error = RuntimeError("1008 BidiGenerateContent session expired")

        class FailingConnect:
            async def __aenter__(self):
                raise error

            async def __aexit__(self, *_args):
                return False

        service = self.make_service(handle="stale-resume-capability")
        service._connection_task = asyncio.current_task()
        service._client = SimpleNamespace(
            aio=SimpleNamespace(
                live=SimpleNamespace(connect=lambda **_kwargs: FailingConnect())
            )
        )

        async def allow_one_retry(_error):
            service._consecutive_failures += 1
            return True

        service._handle_connection_error = AsyncMock(side_effect=allow_one_retry)
        replacement_task = object()

        async def schedule_fresh_session(*, session_resumption_handle):
            self.assertIsNone(session_resumption_handle)
            self.assertIsNone(service._connection_task)
            service._connection_task = replacement_task

        service._connect = AsyncMock(side_effect=schedule_fresh_session)
        with patch.object(gemini_llm.asyncio, "sleep", new_callable=AsyncMock) as sleep:
            await service._connection_task_handler(config=object())

        self.assertIsNone(service._session_resumption_handle)
        self.assertFalse(service._ready_for_realtime_input)
        self.assertIs(service._connection_task, replacement_task)
        service._handle_connection_error.assert_awaited_once_with(error)
        sleep.assert_awaited_once_with(0.5)
        service._connect.assert_awaited_once_with(session_resumption_handle=None)

    async def test_fresh_session_reseeds_context_after_expired_handle(self):
        service = self.make_service(handle=None)
        service._run_llm_when_session_ready = False
        service._context = object()
        service._create_initial_response = AsyncMock()

        await service._handle_session_ready(object())

        service._create_initial_response.assert_awaited_once_with(for_reconnect=True)

    async def test_successful_handshake_resets_local_failure_run(self):
        class EndOfReceive:
            def __aiter__(self):
                return self

            async def __anext__(self):
                raise RuntimeError("stop fake receive loop")

        class FakeSession:
            def receive(self):
                return EndOfReceive()

        class SuccessfulConnect:
            async def __aenter__(self):
                return FakeSession()

            async def __aexit__(self, *_args):
                return False

        service = self.make_service(handle=None)
        service._connection_handshake_failures = 2
        service._client = SimpleNamespace(
            aio=SimpleNamespace(
                live=SimpleNamespace(connect=lambda **_kwargs: SuccessfulConnect())
            )
        )
        service._handle_session_ready = AsyncMock()
        service._handle_connection_error = AsyncMock(return_value=False)

        await service._connection_task_handler(config=object())

        self.assertEqual(service._connection_handshake_failures, 0)

    def test_google_genai_1008_error_shape_matches_patch_classifier(self):
        error = APIError(1008, "BidiGenerateContent session expired")
        self.assertTrue(
            gemini_llm._is_expired_session_resumption_error(error)
        )

    def test_non_resumable_server_update_clears_actual_service_handle(self):
        service = self.make_service(handle="old-handle")
        message = SimpleNamespace(
            session_resumption_update=SimpleNamespace(
                resumable=False,
                new_handle=None,
            )
        )

        service._handle_msg_resumption_update(message)

        self.assertIsNone(service._session_resumption_handle)

    async def test_terminal_handshake_error_clears_completed_task_reference(self):
        error = RuntimeError("temporary DNS failure")

        class FailingConnect:
            async def __aenter__(self):
                raise error

            async def __aexit__(self, *_args):
                return False

        service = self.make_service(handle="still-valid-handle")
        service._connection_task = asyncio.current_task()
        service._client = SimpleNamespace(
            aio=SimpleNamespace(
                live=SimpleNamespace(connect=lambda **_kwargs: FailingConnect())
            )
        )
        service._handle_connection_error = AsyncMock(return_value=False)
        service._connect = AsyncMock()

        await service._connection_task_handler(config=object())

        self.assertEqual(service._session_resumption_handle, "still-valid-handle")
        self.assertIsNone(service._connection_task)
        service._connect.assert_not_awaited()

    async def test_resilient_subclass_counter_reset_does_not_make_retry_unbounded(self):
        class ProductionStyleResilientService(gemini_llm.GeminiLiveLLMService):
            async def _handle_connection_error(self, error):
                started = getattr(self, "_connection_start_time", None)
                if (
                    started
                    and time.time() - started >= 30.0
                    and getattr(self, "_consecutive_failures", 0)
                ):
                    self._consecutive_failures = 0
                return await super()._handle_connection_error(error)

        error = RuntimeError("repeated handshake failure")

        class FailingConnect:
            async def __aenter__(self):
                raise error

            async def __aexit__(self, *_args):
                return False

        service = self.make_service(
            handle="resume-handle",
            service_type=ProductionStyleResilientService,
        )
        service._client = SimpleNamespace(
            aio=SimpleNamespace(
                live=SimpleNamespace(connect=lambda **_kwargs: FailingConnect())
            )
        )
        service._connection_start_time = time.time() - 60.0
        service._connect = AsyncMock(side_effect=lambda **_kwargs: setattr(
            service, "_connection_task", object()
        ))
        service.push_error = AsyncMock()

        with patch.object(gemini_llm.asyncio, "sleep", new_callable=AsyncMock) as sleep:
            for _ in range(3):
                service._connection_task = asyncio.current_task()
                await service._connection_task_handler(config=object())

        self.assertEqual(service._connection_handshake_failures, 3)
        self.assertEqual(service._consecutive_failures, 1)
        self.assertEqual(service._connect.await_count, 2)
        self.assertEqual([call.args[0] for call in sleep.await_args_list], [0.5, 1.0])
        service.push_error.assert_awaited_once()
        self.assertIsNone(service._connection_task)
