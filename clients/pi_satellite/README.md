# Raspberry Pi voice satellite

Turn a Raspberry Pi with a USB speakerphone into a Pipecat Assist satellite. The Pi handles audio and optional wake word detection locally. The app runs the selected pipeline. The client uses the same `va-pipecat` v1 WebSocket as ESPHome, with 16 kHz microphone audio and 24 kHz playback.

Adapted from [Timo Lyytinen's Linux client](https://github.com/timoly/pipecat-homeassistant/tree/f74eb419c97e3397121fa6360b8eaafda4c7fd88/clients/pi_satellite) under the repository's MIT license. The automated tests use simulated audio devices. Verify your sound card and wake word on the target Pi before enabling unattended use.

## Set up the Pi

Use Linux with ALSA and Python 3.11 or newer. Copy the contents of this directory, including `wake_word.py`, to `~/pipecat-satellite` on the Pi. Run these commands as the user who owns the sound devices.

```sh
cd ~/pipecat-satellite
sudo apt install alsa-utils python3-venv
python3 -m venv .venv
.venv/bin/python -m pip install 'websockets>=17.3,<18'
mkdir -p ~/.config
test -e ~/.config/pipecat-satellite.toml || install -m 600 config.example.toml ~/.config/pipecat-satellite.toml
arecord -l
aplay -l
```

Edit `~/.config/pipecat-satellite.toml`. Replace the example URL with the complete value under **Runtime → ESPHome satellite** in the app. Use a host the Pi can reach. Keep the query string, including the selected flow. Set the two ALSA devices using the card names reported above, for example `plughw:CARD=PowerConf`.

The URL contains a secret. The client sends it as a bearer header and refuses redirects. Use the plain `ws://` endpoint only on a trusted network. Use a TLS endpoint with `wss://` across untrusted networks. Keep the configuration file private and out of Git.

## Test a conversation

```sh
.venv/bin/python satellite.py
```

Press Enter to talk, `s` then Enter to stop and `q` then Enter to quit. The client opens the audio devices after checking the server handshake. It reads the microphone locally while connected and sends audio only during a conversation started on the Pi. Transcripts appear only on an interactive terminal. A quiet wake closes after seven seconds. The default maximum conversation length is three minutes.

Keep `barge_in = false` for separate speakers and microphones. Set it to `true` for a speakerphone with echo cancellation if you want to interrupt a reply by speaking. Set `log_level = "DEBUG"` temporarily to diagnose clipping. Audio recording for missed wake words is disabled by default. Enabling both DEBUG and `wake_word_save_near_misses` saves short microphone recordings in the temporary directory until removed.

## Optional hands-free mode

Install [pyopen-wakeword](https://pypi.org/project/pyopen-wakeword/) in the same environment on a supported Pi. Set `wake_word_model = "okay_nabu"` in the TOML file and restart the client. Check that the wake word starts a conversation and that the microphone stops streaming at the end.

```sh
.venv/bin/python -m pip install pyopen-wakeword
.venv/bin/python satellite.py
```

Once hands-free operation works, install the optional user service. It has no keyboard input. To run it before login, enable lingering for the service user as described in the unit file.

```sh
mkdir -p ~/.config/systemd/user
cp pipecat-satellite.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now pipecat-satellite
journalctl --user-unit=pipecat-satellite -f
```

Use `systemctl --user disable --now pipecat-satellite` to stop automatic startup and release the microphone.
