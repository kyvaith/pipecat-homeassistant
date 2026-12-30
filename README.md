<p align="center">
  <img src="https://raw.githubusercontent.com/kyvaith/pipecat-homeassistant/main/addons/pipecat_assist/logo.png" alt="Pipecat Assist" width="420">
</p>

# Pipecat Home Assistant

<p align="center">
  <a href="https://github.com/kyvaith/pipecat-homeassistant/actions/workflows/ci.yml">
    <img alt="CI" src="https://github.com/kyvaith/pipecat-homeassistant/actions/workflows/ci.yml/badge.svg?branch=main">
  </a>
  <a href="https://github.com/kyvaith/pipecat-homeassistant/actions/workflows/publish.yml">
    <img alt="Publish add-on image" src="https://github.com/kyvaith/pipecat-homeassistant/actions/workflows/publish.yml/badge.svg">
  </a>
  <a href="https://github.com/kyvaith/pipecat-homeassistant/releases">
    <img alt="Latest release" src="https://img.shields.io/github/v/release/kyvaith/pipecat-homeassistant?label=release">
  </a>
  <a href="LICENSE">
    <img alt="License" src="https://img.shields.io/github/license/kyvaith/pipecat-homeassistant">
  </a>
  <a href="https://www.home-assistant.io/">
    <img alt="Home Assistant" src="https://img.shields.io/badge/Home%20Assistant-add--on%20%2B%20integration-41BDF5?logo=homeassistant&logoColor=white">
  </a>
  <a href="https://github.com/pipecat-ai/pipecat">
    <img alt="Pipecat" src="https://img.shields.io/badge/Pipecat-realtime%20voice-111111">
  </a>
</p>

Pipecat Assist brings realtime, multimodal Pipecat assistants to Home
Assistant. It lets you talk to speech-to-speech realtime models, build custom
Pipecat pipelines from cloud and local AI services, and keep Home Assistant
device control through MCP.

## New in 0.2.9 · Give your assistant a voice on a Raspberry Pi

**A Raspberry Pi can now join your Home Assistant voice setup.** Connect a USB speakerphone,
press Enter to talk, or let the Pi listen for a wake word locally. Start with
the [Raspberry Pi satellite guide](clients/pi_satellite/README.md).

- **Gemini Live** can search Google from the voice session and still use
  Home Assistant tools. In **Web Search**, enable **Use Google Search directly
  in Gemini Live**. This uses the Gemini Live key and leaves the separate
  search provider idle for that session.
- **GPT-Live** can speak in short replies while its backend follows detailed
  tool instructions. Set **Voice instructions (optional)** in the model step,
  or leave it blank to keep sharing the backend instructions. Each new
  session gets the app host's date, time and UTC offset.
- **Local models** keep a leading `<think>` block out of speech and chat.
  Custom OpenAI-compatible servers need an explicit base URL. Set the key
  on the local integration if your server requires one.
- **Home Assistant tools** can reconnect once when the MCP server reports
  an expired session. A timeout never triggers this retry.

Update the app and HACS integration together, then restart Home Assistant.
See the [0.2.9 release notes](docs/releases/v0.2.9.md) for setup details
and the [community review](docs/community-forks.md) for the contributors
behind these improvements.

## New in 0.2.8 · Ready when you speak

**Your ESPHome satellite stays ready. GPT-Live connects when microphone audio arrives.**
The first words are buffered while the session opens, and an idle connection closes
automatically. You can cap follow-up questions or keep talking hands-free.

Gemini Live now hears your first question in WebRTC even with greetings disabled.
An expired Gemini session can recover with the conversation history intact.
Pipecat **1.19.0** also brings streaming OpenAI Realtime speech synthesis,
multilingual transcription hints, Soniox echo cancellation and finer control over
how Cartesia reads names, dates and numbers.

> **Upgrading from before 0.2.8?** Update the app and HACS integration together.
> Older versions exposed configuration and the satellite token on the network.
> In **Runtime → ESPHome satellite**, select **Rotate satellite token on save**,
> save, update manual endpoints and restart the app. Use the authenticated
> Home Assistant proxy for the dashboard. See the [full release notes and migration steps](docs/releases/v0.2.8.md).

## What Pipecat Assist offers

- **Realtime voice assistants** over WebRTC, with Gemini Live as the default
  first-run speech-to-speech pipeline.
- **Custom pipeline builder** for speech-to-speech and composed realtime flows:
  mix STT, LLM, TTS, memory, web search, Home Assistant tools, and Pipecat
  Flows in one runtime profile.
- **Cloud provider integrations** for Gemini, OpenAI (including GPT-Live), Soniox, Deepgram,
  Speechmatics, Cartesia, Gradium, ElevenLabs, Google Cloud TTS, AWS Bedrock,
  AWS Nova Sonic, and OpenAI-compatible endpoints.
- **Local AI options** through Ollama, local runtime endpoints, and custom
  OpenAI-compatible services.
- **Multiple MCP servers**, including the built-in Home Assistant MCP server,
  the Home Assistant MCP add-on, and additional custom MCP endpoints.
- **Visual Pipecat Flow editing** for composed realtime pipelines, including
  conditional conversation graphs and MCP-backed tool calls.
- **Audio debugging, session memory, and web search** as first-class runtime
  features rather than hidden provider toggles.
- **Home Assistant AI Tasks support** for generated data and image-generation
  tasks, using dedicated image providers such as Google Imagen or fal.

## Where you can use it

- **Pipecat Assist add-on UI**: a full-width assistant card for quick browser
  testing and pipeline development.
- **Lovelace dashboard card**: a dedicated realtime card with live transcript,
  smooth scrolling, and the most responsive full-duplex conversation path.
- **Home Assistant Assist**: the custom component exposes Pipecat Assist as
  Conversation, Speech-to-text, and Text-to-speech.
- **Home Assistant AI Tasks / AI Actions**: Pipecat Assist can be selected for
  generated-data and image-generation tasks where your Home Assistant version
  exposes AI Task entities.
- **ESPHome voice satellites**: the included `va_pipecat` component provides
  wake-word turns, live transcripts, deterministic UI phases, follow-up
  conversation, and full-duplex barge-in over an authenticated raw-PCM
  WebSocket.
- **[Raspberry Pi voice satellite](clients/pi_satellite/README.md)** turns a
  Linux device and a USB speakerphone into a room assistant. Start with the
  keyboard or enable local wake word detection for hands-free use.
- **Pipecat ESP32 clients**: the existing SmallWebRTC `/api/offer` endpoint
  remains available for standalone `pipecat-esp32` firmware.

The Home Assistant Assist path uses an advanced Pipecat Live Bridge so HA
Assist can talk to native speech-to-speech models such as Gemini Live and
OpenAI GPT-Live. Because HA Assist itself is still not a full-duplex WebRTC
client, this bridge cannot provide true barge-in while the assistant is
speaking. The Lovelace card and add-on assistant card remain the more
responsive realtime experience.

### OpenAI GPT-Live

Add the **OpenAI GPT-Live** pipeline preset and configure its separate
integration with an OpenAI project API key. `gpt-live-1` handles audio and
turn-taking; the **Backend integration** setting delegates tool use and complex
requests to OpenAI Responses or to an enabled text-model integration such as
Anthropic, Ollama, or an OpenAI-compatible server. MCP and web-search tools go
to the selected backend. Leave the Live WebSocket endpoint blank for OpenAI;
for a compatible gateway, enter its complete Live WebSocket URL.

Use GPT-Live with the add-on voice panel, Lovelace card, realtime voice
satellites, or classic Home Assistant Assist. For classic Assist:

1. Make the **OpenAI GPT-Live** pipeline active in the Pipecat Assist app.
2. In your Home Assistant voice assistant, select **Pipecat Assist** for
   **Conversation agent**, **Speech-to-text**, and **Text-to-speech**.
3. Turn off **Prefer handling commands locally** so Home Assistant does not
   run its local agent on an utterance GPT-Live has already handled. Start
   the conversation with the microphone.

The Pipecat Live Bridge streams microphone audio to GPT-Live and returns the
model's original transcript, spoken reply, and audio. Classic Assist plays
the reply once the turn has finished, without barge-in. Failed voice turns,
text-only messages, and standalone TTS requests do not fall back to another
model. A separately configured backend for tools or reasoning is delegation,
not a fallback.

## Installation

The Supervisor app runs Pipecat. The separate Home Assistant integration
adds the dashboard card, Assist, and AI Task entities. Install both for the
full experience; HACS and Marketplace install only the integration.

1. **Open the companion integration in HACS or Marketplace.**

   [![Open the Pipecat Assist integration](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=kyvaith&repository=pipecat-homeassistant&category=integration)

   You can also search for **Pipecat Assist** in **Settings > Marketplace**
   (Home Assistant 2026.11 or newer) or **HACS**. If it is not in the catalog
   yet, add the same repository URL as a custom repository of type
   **Integration**.

2. Install the integration and restart Home Assistant when prompted.

3. Add **Pipecat Assist** in **Settings > Devices & services**. On Home
   Assistant OS, select **Install and start Pipecat Assist** if the app is
   missing. The wizard adds the app repository when needed, installs the app,
   and connects once the server responds. If the app is already installed, the
   wizard detects its URL or offers to start it. To use your own server, enter
   its URL instead.

4. In **Settings > Voice assistants**, select **Pipecat Assist** in all three
   categories:

   - Conversation agent / LLM
   - Speech-to-text
   - Text-to-speech

   Use the single Pipecat Assist language entry. The actual voice, language,
   and provider settings are configured inside the add-on pipeline.

5. Optional: where your Home Assistant version exposes **AI Tasks** or **AI
   Actions**, select **Pipecat Assist** for LLM task handling, generated data,
   and image generation. Configure **Integrations > Google Imagen** or
   **Integrations > fal Image Generation** in the add-on, then choose the image
   provider in **Runtime > Image task provider** when you want a specific
   backend instead of the first enabled one.

6. Open the Pipecat Assist add-on UI and configure a provider:

   - Easiest start: create a Google AI Studio API key and paste it into
     **Integrations > Google Gemini Live**.
   - Advanced setup: create or edit a custom pipeline with your preferred cloud
     providers, local AI endpoints, and MCP servers.

7. Add the **Pipecat Assist** Lovelace card to a dashboard and start talking.

**Manual app installation:** Use the link below to open the repository prompt
in Home Assistant. Confirm, then install and start **Pipecat Assist** from the
**Pipecat Home Assistant** section of the app store. For older x86-64 CPUs that
lack x86-64-v2 support, select **Pipecat Assist Legacy amd64** instead.

[![Add the Pipecat Assist app repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fkyvaith%2Fpipecat-homeassistant)

## Screenshots

![Pipecat Assist Lovelace card on a Home Assistant dashboard](docs/screenshots/lovelace-card-dashboard.png)

![Pipecat Assist add-on assistant card](docs/screenshots/addon-assistant-card.png)

![Pipeline builder with realtime steps](docs/screenshots/pipeline-builder.png)

![Integration catalog](docs/screenshots/integrations-catalog.png)

![Pipecat Flow editor](docs/screenshots/pipecat-flow-editor.png)

## Repository layout

- `addons/pipecat_assist` - the Home Assistant app/add-on. It runs Pipecat,
  exposes a configuration UI through Ingress, serves WebRTC and ESPHome
  satellite transports, and connects to Home Assistant MCP.
- `addons/pipecat_assist/ui-src` - the React source for the pipeline editor
  shipped as static assets inside the add-on image.
- `components/va_pipecat` - the ESPHome external component and its device-side
  PCM transport.
- `clients/pi_satellite` - standalone Raspberry Pi client, example configuration
  and optional systemd user service.
- `custom_components/pipecat_assist` - a Home Assistant integration that
  exposes Pipecat Assist as Conversation, STT, TTS, AI Task entities, and the
  realtime Lovelace card assets and authenticated audio relay.
- `.github/workflows` - CI and GHCR publishing workflows for multi-arch Home
  Assistant images.

## Architecture

```mermaid
flowchart LR
    ESPHome["ESPHome va_pipecat satellite"] -->|"PCM WebSocket /api/assist/esphome"| Addon["Pipecat Assist add-on"]
    ESP32["Standalone Pipecat ESP32"] -->|"SmallWebRTC /api/offer"| Addon
    Browser["HA Ingress UI"] --> Addon
    HAConv["HA Assist bridge"] -->|"Conversation / STT / TTS HTTP bridge"| Addon
    Lovelace["Lovelace card"] -->|"Authenticated WebSocket audio"| Component
    Component -->|"Full-duplex PCM"| Addon
    Addon -->|"Pipecat S2S"| Realtime["Gemini Live / OpenAI Realtime / AWS Nova Sonic"]
    Addon -->|"Pipecat composed realtime"| Cascade["STT + LLM + TTS"]
    Cascade --> Flow["Pipecat Flows"]
    Addon -->|"Streamable HTTP /api/mcp"| HAMCP["Home Assistant MCP Server"]
    HAMCP --> Assist["HA Assist APIs and exposed entities"]
```

## Quick start after installation

1. Start the add-on and open the web UI.
2. Open **Integrations > Home Assistant MCP** and click **Test MCP**. In a
   normal Home Assistant add-on install, Pipecat Assist uses the Supervisor
   token automatically.
3. Configure model providers. Gemini Live is the default, and additional
   providers such as OpenAI, Soniox, Deepgram, Cartesia, Gradium, Speechmatics,
   AWS, ElevenLabs, Google Cloud TTS HTTP fallback/Streaming,
   OpenAI-compatible endpoints, Ollama, local runtimes, and Web Search can be
   added from **Integrations**.
4. Choose or create a pipeline. The built-in catalog includes realtime
   speech-to-speech profiles and composed realtime profiles such as
   `Soniox + OpenAI + Cartesia`, `Deepgram + Gemini + Google TTS`, and
   `Speechmatics + AWS Nova Pro + ElevenLabs`.
5. For ESPHome, add the bundled `va_pipecat` external component and enable
   `api.custom_services`. The add-on discovers and provisions the satellite
   automatically. **Runtime > ESPHome satellite** also exposes a manual
   fallback endpoint.

Home Assistant MCP access uses the add-on's Supervisor token by default. Use
**Integrations > Home Assistant MCP > Automatic defaults** to clear custom MCP
overrides and return to the Supervisor-backed defaults. Manually pasted
long-lived access tokens are only needed for custom installations outside the
Supervisor path.

The optional **HA MCP Server Add-on** integration is detected automatically
through the Home Assistant Supervisor API. Pipecat Assist reads the add-on's
generated secret MCP URL and does not require a Bearer token for this
integration. Use Bearer tokens only for custom MCP servers that explicitly
require one.

Gemini Live is the default first-run pipeline. Add a Google AI Studio key in
**Integrations > Google Gemini Live**, keep
`models/gemini-3.1-flash-live-preview` as the realtime model, and use
**Assistant > Start voice test** to verify the browser voice path. The Home
Assistant Assist bridge is best-effort compatibility with the classic HA
Assist path; configure a composed pipeline for STT/TTS, install
`custom_components/pipecat_assist`, add the **Pipecat Assist** integration, and
select **Pipecat Assist** for Conversation, Speech-to-text, and Text-to-speech.

## Pipelines and Pipecat Flows

Pipecat Assist supports two realtime runtime families:

- **Speech-to-speech realtime**: Gemini Live, OpenAI Realtime, and AWS Nova
  Sonic take audio in and return audio directly. These are the lowest-friction
  profiles and Gemini Live remains the first-run default.
- **Composed realtime**: streaming STT, streaming LLM, and streaming TTS are
  chained by Pipecat. These pipelines are still realtime over WebRTC, but each
  stage can use a different provider. Compatible TTS providers can synthesize
  streamed LLM output in sentence or token chunks.

Provider integrations are intentionally split by capability. OpenAI Realtime
and Gemini Live are speech-to-speech providers; OpenAI Cloud and Google Gemini
Cloud are composed/text providers. Session Memory and Web Search are separate
pipeline steps. By default, Web Search selects a cloud LLM provider such as
OpenAI Cloud or Google Gemini Cloud. Device control stays on MCP. Native
Google Search is optional for Gemini Live voice sessions. Turn it off before
switching to a different model with the same Web Search step.

For **OpenAI-compatible** chat, enter the server's base URL. For **Ollama**,
the default is `http://localhost:11434/v1` inside the app. If Ollama runs on
another host, use its address as seen from the app. If either endpoint needs
authentication, enter a key in that integration. Both keep their credentials
separate from the OpenAI cloud key.

Official Pipecat Flows support is enabled for composed realtime pipelines.
It uses `pipecat.flows`, now included in Pipecat itself, rather than the frozen
standalone `pipecat-ai-flows` package.
The flow editor stores nodes, transition functions, JSON schemas, and optional
Home Assistant MCP tool calls. For speech-to-speech services, the UI disables
the Pipecat Flow tile because Pipecat Flows does not currently support Gemini
Live or OpenAI Realtime S2S APIs.

### Turn detection

For composed pipelines, the **Turn** step offers the existing low-latency speech
timeout and the optional **Smart Turn (local)** analyzer bundled with Pipecat.
Smart Turn distinguishes pauses from completed utterances; it does not replace
the STT provider or make a cloud pipeline local.

**Provider-managed** turns are available with OpenAI streaming STT, Speechmatics Linden,
Soniox, Gradium, and Deepgram Flux. Deepgram Nova still needs a local Turn step.
Flux has its own turn detector, and its English/multilingual models have a
different language list from Nova. Unsupported combinations are rejected rather
than silently substituted. Existing pipelines keep their saved turn behavior.

### Household context and Sentient

Pipecat Assist can consume MCP context prompts as well as tools. This allows
Home Assistant LLM API extensions such as
[Sentient](https://github.com/conahmorgan2304/sentient) to supply household
memory and rules through Home Assistant's native MCP Server. Enable the desired
LLM APIs in that server and **MCP context prompts** in the Pipecat Assist MCP
integration. Context is refreshed for each new session or HA Assist turn,
independently of the tool-schema cache. Sentient remains optional; Pipecat
Assist's built-in session memory is still short-lived and in-memory.

## Home Assistant Assist and Lovelace

The custom component exposes Pipecat Assist in all three Home Assistant Assist
slots: Conversation, Speech-to-text, and Text-to-speech. Select the single
`pipecat-assist` language entry; the actual spoken language and voice remain
configured in the add-on pipeline and provider integrations. The HA Assist
bridge is not full-duplex like the Pipecat WebRTC path, but it lets standard HA
Assist entry points call the active Pipecat pipeline where the provider supports
the requested bridge operation.

The Lovelace card is served by the integration at
`/pipecat_assist/pipecat-assist-card.js`, is loaded automatically by the custom
component, and uses the same active Pipecat pipeline as the add-on demo. By
default, full-duplex audio travels through Home Assistant's authenticated
WebSocket connection, including when the dashboard is opened outside the home
network. Dashboard YAML does not need an add-on URL, token, or flow ID. No extra
ports or TURN server are required. Use an HTTPS Home Assistant URL and allow
microphone access; browser and device sound permissions still apply.

Update **both the app and custom component** to use this transport, then restart
Home Assistant and reload the dashboard. An older app/component pair keeps its
existing direct WebRTC behavior. The add-on demo and ESP32 transports are unchanged.

Useful card options:

```yaml
type: custom:pipecat-assist-card
name: Pipecat Assist
animation_on_idle: true
compact_mode: false
accent_color: "#206cff"
audio_buffer_ms: 120
```

`compact_mode` hides the transcript. `audio_buffer_ms` sets the initial PCM
playback buffer (capped at 500 ms for the WebSocket transport), or hints the
browser jitter buffer in WebRTC mode. Higher values trade some responsiveness
for smoother playback. Optional `transport: webrtc` selects direct LAN WebRTC;
`transport: websocket` requires the HA relay. The default `auto` uses the relay
when available. Uncompressed relay audio uses approximately 0.8 Mbit/s combined
input/output before network overhead, so a stable mobile connection is needed.

## Audio debugging

Open **Runtime**, enable **Record audio in/out**, save, and then
run the browser voice test or connect a satellite. The add-on writes separate
WAV files for microphone input and assistant output under `/data/audio-debug`
and exposes download links in the Runtime panel. Use **Clear** after debugging,
because these files may contain private household audio.

## ESPHome satellites

The repository includes the `va_pipecat` ESPHome external component:

```yaml
external_components:
  - source: github://kyvaith/pipecat-homeassistant@v0.2.9
    components: [va_pipecat]

api:
  custom_services: true

va_pipecat:
  id: pipecat_va
  auto_provision: true
  microphone:
    microphone: processed_microphone
    channels: 0
  speaker: assistant_speaker
  barge_in: true
```

The add-on resolves the Home Assistant LAN host and sends the authenticated URL
through the device's native API action. No token-bearing text entity is
created. See [the component reference](components/va_pipecat/README.md) and
[architecture notes](docs/architecture/esphome-satellite.md) for the full
configuration and conversation lifecycle.

Standalone `pipecat-esp32` clients can send the satellite token as a Bearer
credential to the SmallWebRTC `/api/offer` endpoint. A card configured with
a direct `url` can use `satellite_token` for direct WebRTC. Everyone with
access to that dashboard configuration can read it. Prefer the standard
HA proxy by leaving both fields empty.

For a separate Pipecat server, set `PIPECAT_API_TOKEN` in the server
environment. Use a private HTTPS endpoint, then use **Reconfigure** on the
Home Assistant integration to enter its address and API token. The app
trusts local loopback clients, the HA host on the Supervisor bridge and
Supervisor Ingress. Do not expose port 7860 publicly or place an unauthenticated
reverse proxy on a trusted address.

## Vision services

Moondream is a Pipecat vision service for image understanding and visual
question answering, not a text-to-image generator. It is therefore not exposed
as a Home Assistant image-generation backend in this release, but it is a good
candidate for future AI Tasks that analyze image attachments.

## Development

The add-on source is in `addons/pipecat_assist`. Version 0.2.9 uses Pipecat 1.19.0
and Python 3.12 or 3.13. The container includes Python 3.12; no Home Assistant
Core Python upgrade is needed. Cloud credentials are never part of an image.

```bash
python -m compileall addons/pipecat_assist/app custom_components/pipecat_assist
python -m pip install -e addons/pipecat_assist PyYAML
python -m unittest discover -s tests -v
```

For the React UI:

```bash
cd addons/pipecat_assist/ui-src
pnpm install
pnpm build
```

For a container build:

```bash
docker build -t pipecat-assist:dev addons/pipecat_assist
```

Container dependencies are pinned in `requirements.lock`, with a separate
NumPy 1.x lock for the legacy amd64 image. Regeneration commands are recorded
at the top of each lockfile. CI tests both images, the frontend build, MCP
contracts, provider construction, and aligned release versions. Synthetic
audio checks against a running installation are documented in
[the validation guide](docs/runtime-validation.md).

## References

- Pipecat: https://github.com/pipecat-ai/pipecat
- Pipecat Flows: https://github.com/pipecat-ai/pipecat-flows
- Pipecat Flows Editor: https://github.com/pipecat-ai/pipecat-flows-editor
- Pipecat ESP32: https://github.com/pipecat-ai/pipecat-esp32
- Pipecat Google image generation: https://docs.pipecat.ai/api-reference/server/services/image-generation/google
- Pipecat fal image generation: https://docs.pipecat.ai/api-reference/server/services/image-generation/fal
- Pipecat Moondream vision service: https://docs.pipecat.ai/api-reference/server/services/vision/moondream
- Home Assistant MCP server: https://www.home-assistant.io/integrations/mcp_server/
- Home Assistant app docs: https://developers.home-assistant.io/docs/apps/configuration/
