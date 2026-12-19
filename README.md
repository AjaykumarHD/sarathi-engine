# SARATHI Engine — Reusable Spoken-Kannada (ಆಡುಭಾಷೆ) Voice AI Pipeline

A modular, reusable voice-interactive AI companion stack built around **everyday spoken Kannada (ಆಡುಭಾಷೆ)**, **live social style mirroring** (`ಮಚ್ಚಾ`, `ಮಗಾ`, `ಬ್ರೋ`, `ಡ್ಯೂಡ್`, polite `ಸರ್/ಮೇಡಂ`), **custom Vocal Intelligence (VQ) DSP prosody**, and **Kannada phoneme-to-angle (`0°–135°`) mechanical lip-sync**.

## Architecture

1. **STT (`sarathi/stt.py`):** Gnani AI STT (`kn-IN` primary, `en-IN` sequential fallback to avoid rate limits).
2. **Style Mirroring (`sarathi/style_mirror.py`):** Sticky session detector for Kannada/Kanglish slang, formality, and code-mixing.
3. **Brain (`sarathi/brain.py`):** Google Gemini (`gemini-3.5-flash-lite`) returning structured JSON `(emotion, reply)` with pluggable persona prompts.
4. **Written -> Talking Kannada (`sarathi/spoken_kannada.py`):** Two-stage *ಆಡುಭಾಷೆ* dialogue director + deterministic colloquial rule engine.
5. **VQ Prosody DSP + TTS (`sarathi/vq_dsp.py`):** Parses custom vocal tags (`<ChestVoice>`, `<MiddleVoice>`, `<HeadVoice>`, `<CharChild>`, `<SuspensePause>`, etc.), synthesizes via Gnani `timbre-v3.0`, and applies `ffmpeg`/`numpy` pitch, tempo, EQ, and 15 ms cosine-faded stitching.
6. **Kannada Lip-Sync (`sarathi/visemes.py` + `web/index.html` + `firmware/mouth_servo_uno.ino`):** Maps Kannada vowels, *ottaksharas*, and bilabials to smooth `0°–135°` servo angles for an Arduino Uno on Pin 9.

---

## Push This Folder to GitHub

1. Create a new empty repository on GitHub named `sarathi-engine` — do **not** initialize with README or `.gitignore`.
2. Extract `sarathi-engine.zip`, open a terminal inside `sarathi-engine/`, and run:

```bash
git init
git add .
git commit -m "Initial commit: modular SARATHI spoken-Kannada voice AI engine"
git branch -M main
git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/sarathi-engine.git
git push -u origin main
```

---

## Run Locally (Ubuntu / Windows)

```bash
cp .env.example .env
# Edit .env and paste your GNANI_API_KEY and GEMINI_API_KEY

pip install -e .
# Install the Gnani Python SDK (same pip command used in your Colab Cell 1)

uvicorn server.app:app --host 0.0.0.0 --port 8000 --reload
```

Open `http://localhost:8000` in Chrome or Edge.

---

## Run Offline Tests

```bash
python -m unittest discover -s tests -v
```

---

## Reuse in Any Other Python / Colab Project

```bash
pip install "git+https://github.com/<YOUR_GITHUB_USERNAME>/sarathi-engine.git"
```

```python
from sarathi import SarathiConfig, SarathiVoiceEngine

engine = SarathiVoiceEngine(SarathiConfig(
    gnani_api_key="...",
    gemini_api_key="...",
    voice_name="Shivani",
))

# Use just the Written -> Talking Kannada module
print(engine.to_spoken_kannada("ಸ್ನೇಹಿತರು ಒಳ್ಳೆಯ ಸಲಹೆ ಕೇಳುವುದಿಲ್ಲ."))
```

## REST API Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/` | 16-expression SVG cartoon face terminal with Web Serial servo sync |
| `POST` | `/chat-voice` | Full audio-in -> audio-out voice loop |
| `POST` | `/v1/chat-text` | Text-in -> spoken Kannada + VQ audio + visemes |
| `POST` | `/v1/spoken-kannada` | Convert formal written Kannada into natural *ಆಡುಭಾಷೆ* |
| `POST` | `/v1/speak` | Synthesize VQ-tagged Kannada text into WAV + visemes |
| `POST` | `/v1/visemes` | Generate smoothed `0°–135°` servo trajectory from Kannada text |
| `POST` | `/reset-style` | Reset mirrored slang/vibe and chat history |
