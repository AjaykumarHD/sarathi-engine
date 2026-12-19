# SARATHI Engine — Spoken-Kannada (ಆಡುಭಾಷೆ) Voice AI & Lip-Sync Pipeline

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Microservice-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Gemini API](https://img.shields.io/badge/Brain-Gemini_3.5_Flash_Lite-4285F4?logo=google&logoColor=white)](https://ai.google.dev/)
[![Hardware](https://img.shields.io/badge/Hardware-Arduino_Uno_Servo-00979D?logo=arduino&logoColor=white)](firmware/mouth_servo_uno.ino)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**SARATHI Engine** is a modular, reusable voice-interactive AI companion framework built around **everyday spoken Kannada (ಆಡುಭಾಷೆ)** rather than stiff textbook phrasing. It combines live **social style mirroring**, a **two-stage written-to-spoken Kannada pipeline**, a **custom Vocal Intelligence (VQ) audio DSP engine**, a **16-expression SVG web terminal**, and **Kannada phoneme-to-angle (`0°–135°`) mechanical lip-sync** over USB Serial.

---

## Key Features

- **Written → Talking Kannada (ಆಡುಭಾಷೆ) Pipeline:** Converts formal LLM output (*ಗ್ರಾಂಥಿಕ ಕನ್ನಡ*) into natural conversational Kannada using a dedicated dialogue-director stage plus a deterministic colloquial contraction engine (e.g., `ಒಳ್ಳೆಯ` → `ಒಳ್ಳೆ`, `ಕೇಳುವುದಿಲ್ಲ` → `ಕೇಳಲ್ಲ`, `ಸ್ನೇಹಿತರು` → `ಫ್ರೆಂಡ್ಸ್`).
- **Live Style & Vibe Mirroring:** Automatically detects and mirrors the speaker's slang, formality, and Kanglish level across turns (`ಮಚ್ಚಾ`, `ಮಗಾ`, `ಬ್ರೋ`, `ಡ್ಯೂಡ್`, `ಗುರು`, `ಬಾಸ್`, `ಅಣ್ಣ/ಅಕ್ಕ`, or polite `ಸರ್/ಮೇಡಂ`).
- **Custom Vocal Intelligence (VQ) Prosody DSP:** Parses custom vocal-coaching tags (`<ChestVoice>`, `<MiddleVoice>`, `<HeadVoice>`, `<FastExcited>`, `<SlowThoughtful>`, `<CharChild>`, `<CharStrict>`, `<CharCalmElder>`, `<ProcessPause>`, `<SuspensePause>`) on top of Gnani's 13 native `timbre-v3.0` tags, applying real-time `ffmpeg`/`numpy` pitch shifting, tempo adjustment, EQ, and 15 ms cosine-faded segment stitching.
- **Kannada Unicode Lip-Sync (`0°–135°`):** Maps Kannada vowels, *ottaksharas*, and bilabials (`ಪ, ಬ, ಮ` → `0°–8°`; `ಆ, ಾ` → `132°–135°`) into smoothed continuous jaw angles synced to audio playback for both the on-screen SVG face and a physical Arduino Uno servo.
- **Modular & Reusable:** Install as a Python package (`sarathi`), run as a FastAPI REST microservice (`server`), or deploy via Docker / Google Colab.

---

## System Architecture

```text
User Speech (WebM / WAV)
   │
   ▼
[0] Sequential STT (sarathi/stt.py)
    └─ Gnani STT: kn-IN primary → en-IN fallback (avoids 429 rate limits)
   │
   ▼
[1] Live Style Mirroring (sarathi/style_mirror.py)
    └─ Tracks sticky slang, register (casual vs. respectful), and Kanglish mix
   │
   ▼
[2] Conversational Brain (sarathi/brain.py)
    └─ Gemini (gemini-3.5-flash-lite) → JSON { emotion, plain Kannada reply }
   │
   ▼
[3] Spoken Kannada Converter (sarathi/spoken_kannada.py)
    └─ LLM dialogue director + regex contraction rules → tagged ಆಡುಭಾಷೆ
   │
   ▼
[4] VQ Prosody DSP + TTS (sarathi/vq_dsp.py)
    └─ Gnani timbre-v3.0 + ffmpeg pitch/tempo/EQ + silence injection + fade stitch
   │
   ▼
[5] Expressive Face & Mechanical Lip-Sync (sarathi/visemes.py + web/ + firmware/)
    └─ 16-expression SVG face + smoothed 0°–135° Web Serial → Arduino Uno (Pin 9)
```

---

## Project Structure

```text
sarathi-engine/
├── sarathi/                     # Reusable core Python library
│   ├── __init__.py
│   ├── config.py                # SarathiConfig, voices & VQ DSP profiles
│   ├── stt.py                   # Gnani STT (kn-IN primary, en-IN fallback)
│   ├── style_mirror.py          # Live slang, register & Kanglish detector
│   ├── brain.py                 # Gemini JSON brain with pluggable personas
│   ├── spoken_kannada.py        # Written -> Talking Kannada (ಆಡುಭಾಷೆ) engine
│   ├── vq_dsp.py                # Custom VQ tag parser, ffmpeg DSP & TTS
│   ├── visemes.py               # Kannada Unicode -> 0°–135° jaw trajectory
│   └── pipeline.py              # End-to-end SarathiVoiceEngine orchestrator
├── server/
│   └── app.py                   # FastAPI microservice & web terminal host
├── web/
│   └── index.html               # 16-expression SVG face + Web Serial controller
├── firmware/
│   └── mouth_servo_uno.ino      # Arduino Uno Pin 9 servo firmware (115200 baud)
├── examples/
│   ├── reuse_in_another_app.py  # Custom persona & standalone stage reuse
│   └── colab_quickstart.py      # 2-cell Google Colab + Cloudflare tunnel guide
├── tests/
│   └── test_offline.py          # Offline unit tests (no API keys required)
├── Dockerfile
├── pyproject.toml
├── requirements.txt
└── .env.example
```

---

## Quick Start (Local — Ubuntu / Windows)

### Prerequisites
- Python **3.10+**
- `ffmpeg` installed and available on your `PATH`
- API keys for **Gnani AI** (`GNANI_API_KEY`) and **Google Gemini** (`GEMINI_API_KEY`)

### 1. Clone & Configure
```bash
git clone [https://github.com/AjaykumarHD/sarathi-engine.git](https://github.com/AjaykumarHD/sarathi-engine.git)
cd sarathi-engine

cp .env.example .env
# Open .env and add your GNANI_API_KEY and GEMINI_API_KEY
```

### 2. Install Dependencies
```bash
pip install -e .
# Also install your Gnani Python SDK package (same pip command used in Colab Cell 1)
```

### 3. Run the Server
```bash
uvicorn server.app:app --host 0.0.0.0 --port 8000 --reload
```

Open **`http://localhost:8000`** in Chrome or Edge (Web Serial requires a Chromium-based browser).

---

## Run with Docker

```bash
docker build -t sarathi-engine .
docker run --env-file .env -p 8000:8000 sarathi-engine
```

---

## Hardware Setup (Arduino Uno Lip-Sync)

1. Flash [`firmware/mouth_servo_uno.ino`](firmware/mouth_servo_uno.ino) onto an **Arduino Uno**.
2. Wire your jaw servo motor:
   - **Signal** → Digital **Pin 9**
   - **VCC** → `5V` (external 5 V supply recommended for high-torque servos, sharing common `GND`)
   - **GND** → `GND`
3. Connect the Arduino Uno to your laptop via USB, open the SARATHI web terminal in Chrome/Edge, and click **Connect Mouth (USB Serial)** (`115200` baud).

---

## Reuse in Other Python or Google Colab Projects

Install directly from GitHub:

```bash
pip install "git+[https://github.com/AjaykumarHD/sarathi-engine.git](https://github.com/AjaykumarHD/sarathi-engine.git)"
```

Use the full engine or borrow individual modules with a custom persona:

```python
import os
from sarathi import SarathiConfig, SarathiVoiceEngine

engine = SarathiVoiceEngine(SarathiConfig(
    gnani_api_key=os.environ["GNANI_API_KEY"],
    gemini_api_key=os.environ["GEMINI_API_KEY"],
    voice_name="Shivani",
))

# 1. Use ONLY the Written -> Talking Kannada converter
talking = engine.to_spoken_kannada("ಸ್ನೇಹಿತರು ಒಳ್ಳೆಯ ಸಲಹೆ ಕೇಳುವುದಿಲ್ಲ.")
print(talking)

# 2. Run a full text turn with 0°–135° servo trajectory
result = engine.process_text_turn("ಹಾಯ್ ಬ್ರೋ, ಇವತ್ತು ಏನ್ ಸ್ಪೆಷಲ್?", include_timeline=True)
print(result["vibe_label"], "|", result["emotion"], "|", result["reply"])
```

See [`examples/colab_quickstart.py`](examples/colab_quickstart.py) for running SARATHI in Google Colab with a Cloudflare Quick Tunnel.

---

## REST API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Interactive 16-expression SVG face terminal with Web Serial lip-sync |
| `GET` | `/health` | Service health check |
| `POST` | `/chat-voice` | Full audio-in → spoken Kannada + VQ-DSP audio + visemes |
| `POST` | `/v1/chat-text` | Text-in → spoken Kannada + VQ-DSP audio + optional servo timeline |
| `POST` | `/v1/spoken-kannada` | Convert formal written Kannada into natural *ಆಡುಭಾಷೆ* |
| `POST` | `/v1/speak` | Synthesize VQ-tagged Kannada text into base64 WAV + visemes |
| `POST` | `/v1/visemes` | Generate smoothed `0°–135°` servo keyframes from Kannada text |
| `POST` | `/reset-style` | Reset mirrored slang/vibe state and conversation history |

---

## Running Offline Tests

Verify the style-mirroring engine, colloquial Kannada rules, and viseme timeline generator without any API keys:

```bash
python -m unittest discover -s tests -v
```

---

## Author & License

Built by **[Ajay Kumar HD](https://github.com/AjaykumarHD)**.  
Released under the **MIT License** — see [`LICENSE`](LICENSE) for details.
