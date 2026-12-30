# Community fork review

On 30 December 2026 we compared 79 public branch tips from 16 forks with
[v0.2.8](https://github.com/kyvaith/pipecat-homeassistant/releases/tag/v0.2.8)
(`5490b1b`). Of those tips, 28 had history outside the release. They included
211 distinct commits, counting shared history once. Some of those changes
were already on the project's development branch or had landed through a
different commit.

We compared commit histories and diffs from the common ancestors, then
checked promising changes against the current app, Home Assistant integration
and satellite protocol. The priorities were everyday usefulness, compatibility
with existing pipelines, privacy and a way to test each change. The links below
point to the original contributions or the fork where no patch was needed.
The selected changes ship in [Pipecat Assist 0.2.9](releases/v0.2.9.md).

## Changes adapted for 0.2.9

| Fork | Branches | What we took and how it changed |
| --- | ---: | --- |
| [timoly](https://github.com/timoly/pipecat-homeassistant/commit/f74eb419c97e3397121fa6360b8eaafda4c7fd88) | 1 | Adapted Timo Lyytinen's [Linux satellite](../clients/pi_satellite/README.md) with ALSA, local wake words and keyboard control. The client checks the server audio format, sends credentials in a header, handles short replies and requires a local wake to start streaming. Also used the idea of dating web searches. Kept our Pipecat runtime and left hardware-specific firmware with the fork. |
| [jgvsaramago](https://github.com/jgvsaramago/pipecat-homeassistant/commit/0413870e28e181918183400a6446f132ee4bb6a1) | 1 | Added optional Google Search in Gemini Live voice sessions alongside MCP, including the classic Assist bridge. Existing profiles keep their search provider. We left out household prompts and persistent raw session context. |
| [ergo5](https://github.com/ergo5/pipecat-homeassistant/commit/89758afd07953b021a4aa27ea8a37f00f00075ff) | 15 | An MCP server can discard a session while a client stays connected. We reopen it and retry once on an explicit invalid-session response. Timeouts and ambiguous errors never trigger this retry because a device command may already have run. Gemini session recovery had already landed through [#29](https://github.com/kyvaith/pipecat-homeassistant/pull/29). |
| [nobodypb](https://github.com/nobodypb/pipecat-homeassistant-public/commit/789bd4511ad57fc8907b434fade667a779c9e34f) | 17 | Split GPT-Live voice instructions from backend instructions for both hosted and client delegation. An empty voice field keeps the shared prompt. Fixed household weather filters and memory identifiers stayed in the fork. |
| [StefanW86](https://github.com/StefanW86/pipecat-homeassistant/commit/5e4cabb371598030b17de76022f3b4b225af69ef) | 14 | Give each GPT-Live connection the app host's date, time and UTC offset. Kept existing lazy connection setup and request log filtering. Avoided logging raw tool arguments or disconnecting every active satellite after an edit. |
| [jollybully](https://github.com/jollybully/pipecat-homeassistant/commit/3365cdeeb7b90b60f4be09aa7c212e1851c879b2) | 2 | This fork also addressed the spoken model's clock and language. Kept the pipeline's configured language and generate the time when opening the session so stored instructions remain reusable. |
| [virajpadte](https://github.com/virajpadte/ha-vaani/commit/16809872f0f1bfbfe53bd1e4c938192b3ce1c207) | 1 | Added ordered insertion when clicking palette steps, improved [dragging](https://github.com/virajpadte/ha-vaani/commit/18c0361d3dc065a9342e151c83d4284b4008542d) and surfaced [voice test errors](https://github.com/virajpadte/ha-vaani/commit/6ee555c353225557e6ce539e3c3dbee59c0b5d42). Kept explicit drop positions and the full provider selection. HTTP editor ID generation already had a fallback. |
| [giBiLatoR](https://github.com/giBiLatoR/pipecat-homeassistant/commit/e0692cb9063890e8f2286d59f6da9b53907ae24d) | 1 | Hide leading `<think>` blocks even when split across streamed chunks. Use Pipecat's parser and [one system instruction](https://github.com/giBiLatoR/pipecat-homeassistant/commit/b007e905937917fc7003c4a2057319f10b0d86aa) for local templates. Keep literal tags later in an answer. Left model selection to the user. |
| [jvillar](https://github.com/jvillar/pipecat-homeassistant/commit/c200dd4e00c4d14465d5ab4f9cb9f8ab71c1a47f) | 13 | Adapted Spanish goodbyes across voice clients. Both panels wait for complete Spanish and German farewells. Left biometric voice matching and replay of unanswered commands out because they raise consent and duplicate-action concerns. |

The review also uncovered a credential handling issue. Ollama and custom
OpenAI-compatible integrations now use their own endpoint and key across
text, composed speech and GPT-Live delegation. Set a base URL for each
custom endpoint and supply its own key when authentication is required.

## Deferred or already covered

| Fork | Branches | Decision |
| --- | ---: | --- |
| [derron7](https://github.com/derron7/pipecat-homeassistant) | 2 | [Deepslate VAD](https://github.com/derron7/pipecat-homeassistant/commit/99c4818deb31f5fc7661bcf2cd20980aa0a183df) and [ElevenLabs Live](https://github.com/derron7/pipecat-homeassistant/commit/c7c60a91cd9f32ef94e550754ab2d3fb7014421b) are candidates for a separate provider update. The fork uses the 0.1.90 generation of the app. Port the services to Pipecat 1.19 and verify real audio, interruption, cancellation and reconnection before enabling them. |
| [davbebawy](https://github.com/davbebawy/pipecat-homeassistant) | 4 | Legacy amd64 build experiments and image pins target older packaging. Our current release already provides standard and legacy images. Kept its release references. |
| [aldinsmajlovic](https://github.com/aldinsmajlovic/pipecat-homeassistant) | 2 | Main and shared development history. No additional fork-specific patch. |
| [cora-sky](https://github.com/cora-sky/pipecat-homeassistant) | 2 | Main and shared development history. No additional fork-specific patch. |
| [L0s7packeT](https://github.com/L0s7packeT/Pipecat-HA-Assist) | 2 | Main and shared development history. No additional fork-specific patch. |
| [Puneetb](https://github.com/Puneetb/pipecat-homeassistant) | 1 | The branding snapshot is already in the release history. |
| [daxter62](https://github.com/daxter62/pipecat-homeassistant) | 1 | The documentation cleanup is already in the release history. |

## Verification

Run the Python and JavaScript suites from the repository root with the app
dependencies installed.

```sh
python -m unittest discover -s tests -v
node --test tests/test_card_audio.cjs tests/test_editor_ids.cjs
```

Local tests include a real HTTP MCP session rollover, a loopback WebSocket
with simulated audio, Gemini tool configuration, local model streaming,
editor ordering and both voice panels. The frontend also builds with Vite.

When setting up a satellite, verify ALSA capture and playback on a Pi, test a wake word
in room noise, and try a real Gemini Live voice search alongside a harmless
Home Assistant status query. Check GPT-Live delegation with separate prompts
in both the app and classic Assist. This review did not use a production
Home Assistant instance, a physical microphone or paid provider sessions.
