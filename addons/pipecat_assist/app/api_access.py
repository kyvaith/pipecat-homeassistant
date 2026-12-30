"""Access policy for the shared add-on, runner and WebSocket listener."""

from __future__ import annotations

import hmac
import os
import re

from starlette.datastructures import Headers
from starlette.responses import JSONResponse

_VOICE_PATHS = {"/api/assist/browser/stream", "/api/assist/esphome"}
_APP_HOST = re.compile(r"[a-z0-9]+-pipecat-assist(?:-legacy-amd64)?")
_LOCAL_HOSTS = {"localhost", "127.0.0.1", "[::1]"}


def is_offer_path(path: str) -> bool:
    return bool(re.fullmatch(r"(?:/sessions/[a-zA-Z0-9_-]+)?/api/offer", path))


def matches(token: str, expected: str) -> bool:
    return bool(expected) and hmac.compare_digest(token.encode(), expected.encode())


def _authorized(scope) -> bool:
    headers = Headers(scope=scope)
    credential = headers.get("authorization", "")
    if credential.lower().startswith("bearer ") and matches(
        credential[7:].strip(), os.getenv("PIPECAT_API_TOKEN", "")
    ):
        return True

    # Only trust the actual socket peer. Proxy header interpretation is
    # disabled at server startup. HA Ingress authenticates its own users.
    peer = (scope.get("client") or ("",))[0]
    supervised = bool(os.getenv("SUPERVISOR_TOKEN"))
    if supervised and peer == "172.30.32.2":
        return True
    if peer not in {"127.0.0.1", "::1"} and not (supervised and peer == "172.30.32.1"):
        return False

    # A browser on the same machine must not be used as a confused deputy.
    host = headers.get("host", "").lower()
    name = re.sub(r":\d+$", "", host)
    if name not in _LOCAL_HOSTS and not (
        supervised and (name == "172.30.32.1" or _APP_HOST.fullmatch(name))
    ):
        return False
    if headers.get("sec-fetch-site") in {"cross-site", "same-site"}:
        return False
    origin = headers.get("origin")
    return not origin or origin in {f"http://{host}", f"https://{host}"}


class ApiAccess:
    """Deny untrusted requests before they reach any runner or app routes."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        kind = scope["type"]
        if kind in {"http", "websocket"}:
            path = scope["path"]
            # These handlers require a separate satellite secret, including
            # when accessed by an authenticated management client.
            voice = (kind == "websocket" and path in _VOICE_PATHS) or (
                kind == "http" and is_offer_path(path)
            )
            if not voice and not _authorized(scope):
                if kind == "websocket":
                    await send({"type": "websocket.close", "code": 1008})
                else:
                    await JSONResponse(
                        {"detail": "Authentication required"}, status_code=401,
                        headers={"WWW-Authenticate": "Bearer"},
                    )(scope, receive, send)
                return
        await self.app(scope, receive, send)
