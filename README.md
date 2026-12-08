<div align="center">

# PixelCast

Pixel ADB bridge and scrcpy mirror over Tailscale, served from `127.0.0.1:8148`.

[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3-blue?style=flat-square)](src/pixel_cast/server.py)
[![FastAPI](https://img.shields.io/badge/FastAPI-8148-009688?style=flat-square)](src/pixel_cast/server.py)
[![scrcpy](https://img.shields.io/badge/scrcpy-3.x-lightgrey?style=flat-square)](src/pixel_cast/core.py)

</div>

| Port `8148` | Host `127.0.0.1` | Engine `scrcpy 3.x` | Tests `pytest -q` |
| --- | --- | --- | --- |

## 30-Second Quickstart

```bash
git clone https://github.com/1nc0gn30/pixel-cast.git
cd pixel-cast
python3 -m pip install fastapi uvicorn pydantic httpx pytest
./bin/pixel-cast serve --host 127.0.0.1 --port 8148
# open http://127.0.0.1:8148 and http://<tailscale-ip>:8148/mobile
```

Pair and mirror a Pixel over Tailscale wireless debugging:

```bash
./bin/pixel-cast pair <port> <code> --ip <tailscale-ip>
./bin/pixel-cast connect 5555 --ip <tailscale-ip>
./bin/pixel-cast stream --max-size 1440 --bitrate 16M --max-fps 60
```

## Architecture

```mermaid
flowchart LR
    Pixel[Pixel on Tailscale] -->|ADB 5555 + pairing| Core[src/pixel_cast/core.py]
    Core -->|scrcpy 3.x H.264 + Opus| Host[Desktop]
    Core --> API[src/pixel_cast/server.py :8148]
    API -->|/ + /mobile| UI[public/index.html + mobile.html]
    API -->|WS /ws| UI
```

## CLI / API Reference

| Command / Route | Purpose |
| --- | --- |
| `./bin/pixel-cast status` | Tailscale peers, ADB serial, scrcpy PID, battery |
| `./bin/pixel-cast --json status` | Same status payload as JSON |
| `./bin/pixel-cast pair <port> <code>` | Wireless-debugging 6-digit pairing |
| `./bin/pixel-cast connect [5555]` | `adb connect` to the target IP |
| `./bin/pixel-cast disconnect [5555]` | Drop the ADB connection |
| `./bin/pixel-cast stream` | Launch scrcpy mirror window |
| `./bin/pixel-cast stop` | Terminate the scrcpy session |
| `./bin/pixel-cast screenshot [out.png]` | `adb exec-out screencap -p` capture |
| `./bin/pixel-cast battery` | Level, state, temperature, voltage |
| `./bin/pixel-cast key <home\|back\|power>` | Send a hardware keyevent |
| `./bin/pixel-cast text "<string>"` | Type into the focused field |
| `./bin/pixel-cast qr` | Terminal QR for `/mobile` URL |
| `./bin/pixel-cast --tui` | Braille TUI via `bin/pixel-cast-tui` |
| `GET /health`, `GET /api/health` | Service and binary presence |
| `GET /api/status` | Peers, ADB state, stream, battery |
| `POST /api/target` | Set target IP `{ "ip": "<tailscale-ip>" }` |
| `POST /api/pair`, `/api/connect`, `/api/disconnect` | ADB lifecycle |
| `POST /api/tcpip`, `POST /api/scan` | TCP/IP mode, port scan `37000-45000` |
| `POST /api/stream/start`, `/api/stream/stop` | Stream control |
| `GET /api/stream/status` | Stream state and uptime |
| `POST /api/control/key`, `/api/control/text` | Remote input |
| `GET\|POST /api/control/clipboard` | Clipboard sync |
| `GET /api/battery`, `/api/screenshot`, `/api/qr` | Telemetry, PNG, QR |
| `POST /api/upload`, `WS /ws` | File push to `/sdcard/Download/`, live frames |
| `GET /`, `GET /mobile` | Desktop deck, mobile companion |

Verify with the repo suite:

```bash
python3 -m pytest -q
./bin/pixel-cast --help
```

<details>
<summary>Repository tree</summary>

```text
pixel-cast/
├── server.py                  # runner: python3 server.py --host 127.0.0.1 --port 8148
├── src/pixel_cast/
│   ├── core.py                # Tailscale discovery, ADB, scrcpy
│   └── server.py              # FastAPI + WS (:8148), /mobile
├── bin/
│   ├── pixel-cast             # CLI entrypoint
│   └── pixel-cast-tui         # Braille TUI
├── public/
│   ├── index.html             # desktop deck (/)
│   ├── mobile.html            # companion (/mobile)
│   └── app.js
├── electron/main.cjs          # desktop wrapper
├── tests/
│   ├── test_pixel_cast.py
│   └── test_preset_share.mjs
├── netlify.toml
├── pixel-cast.desktop
└── LICENSE
```

</details>

## License

MIT — see [LICENSE](LICENSE). Built by **Neal Frazier Tech (`@1nc0gn30`)** with the **[NullAI Platform](https://nullai.tech)**.
