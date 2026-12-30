"""Exercise the application listener with isolated data and no cloud clients."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "addons" / "pipecat_assist"))
from app import main
from app.config import ConfigStore


class ListenerTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.store = ConfigStore(Path(tmp) / "dummy.json")
        self.enterContext(patch.object(main, "STORE", self.store))
        self.enterContext(patch.dict(os.environ, SUPERVISOR_TOKEN="test", PIPECAT_API_TOKEN="admin"))
        self.secret = self.store.load().satellite_shared_secret
        self.remote = self.client("192.0.2.1")

    def client(self, peer, host="127.0.0.1"):
        return TestClient(main.app, base_url="http://" + host, client=(peer, 1234))

    def test_denies_unauthenticated_reads_writes_and_spoofed_headers(self):
        saved = self.store.load().model_dump()
        for path in ("/", "/api/assist/status", "/api/assist/config", "/docs",
                     "/api/assist/debug/audio", "/api/assist/mcp/history"):
            response = self.remote.get(path, headers={"X-Forwarded-For": "172.30.32.2"})
            self.assertEqual(response.status_code, 401, path)
            self.assertNotIn(self.secret, response.text)
        self.assertEqual(self.remote.put("/api/assist/config", json={"flows": []}).status_code, 401)
        self.assertEqual(self.store.load().model_dump(), saved)

    def test_status_never_contains_shared_secret(self):
        for peer, host in [("172.30.32.1", "b2705758-pipecat-assist:7860"),
                           ("172.30.32.2", "ha.local"), ("127.0.0.1", "localhost:7860")]:
            response = self.client(peer, host).get("/api/assist/status")
            self.assertEqual(response.status_code, 200)
            self.assertNotIn(self.secret, response.text)
            self.assertTrue(response.json()["ok"])

    def test_trust_is_explicit(self):
        path = "/api/assist/config"
        self.assertEqual(self.remote.get(path, params={"token": "admin"}).status_code, 401)
        for token, status in [(self.secret, 401), ("admin", 200)]:
            response = self.remote.get(path, headers={"Authorization": f"Bearer {token}"})
            self.assertEqual(response.status_code, status)
        self.assertEqual(self.client("127.0.0.1", "example.org").get(path).status_code, 401)
        self.assertEqual(self.client("127.0.0.1").get(path, headers={"Origin": "null"}).status_code, 401)
        with patch.dict(os.environ, SUPERVISOR_TOKEN=""):
            self.assertEqual(self.client("172.30.32.2").get(path).status_code, 401)

    def test_token_rotation_invalidates_old_endpoints_and_is_not_repeated(self):
        token = self.store.update_from_public({"rotate_satellite_secret": True}).satellite_shared_secret
        self.assertNotEqual(token, self.secret)
        self.assertEqual(self.store.update_from_public({}).satellite_shared_secret, token)
        self.assertEqual(self.remote.post("/api/offer", params={"token": self.secret}).status_code, 401)
        self.assertEqual(self.remote.post("/api/offer", params={"token": token}).status_code, 404)

    def test_voice_and_admin_credentials_are_separate(self):
        for path in ("/api/offer", "/sessions/room/api/offer"):
            self.assertEqual(self.remote.post(path, headers={"Authorization": "Bearer admin"}).status_code, 401)
            # No RTC routes are installed in the test client.
            self.assertEqual(self.remote.post(path, params={"token": self.secret}).status_code, 404)
        for path, code in [("stt/stream", 1008), ("esphome", 4401), ("browser/stream", 4401)]:
            with self.assertRaises(WebSocketDisconnect) as error:
                with self.remote.websocket_connect("/api/assist/" + path):
                    self.fail("unexpected anonymous stream")
            self.assertEqual(error.exception.code, code)
