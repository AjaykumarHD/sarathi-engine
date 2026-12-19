"""Modular FastAPI Server exposing SARATHI's web terminal and reusable REST endpoints."""

from pathlib import Path
import tempfile
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from sarathi import (
    SarathiConfig,
    SarathiVoiceEngine,
    build_kannada_viseme_sequence,
    generate_smoothed_servo_timeline,
)

load_dotenv()

WEB_HTML_PATH = Path(__file__).resolve().parent.parent / "web" / "index.html"

app = FastAPI(
    title="SARATHI Reusable Kannada Voice AI Engine",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_engine: Optional[SarathiVoiceEngine] = None


def get_engine() -> SarathiVoiceEngine:
    global _engine
    if _engine is None:
        _engine = SarathiVoiceEngine(SarathiConfig())
    return _engine


class SpokenKannadaRequest(BaseModel):
    text: str
    emotion: str = "happy"
    register: str = "friendly_casual"
    address: str = ""
    code_mix: str = "spoken_kannada"
    use_llm: bool = True


class SpeakRequest(BaseModel):
    tagged_text: str
    voice: Optional[str] = None
    include_timeline: bool = False


class ChatTextRequest(BaseModel):
    text: str
    persona: Optional[str] = None
    voice: Optional[str] = None
    mirror_enabled: Optional[bool] = None
    include_timeline: bool = False


class VisemeRequest(BaseModel):
    text: str
    duration_sec: float = 2.0
    step_ms: int = 25
    min_angle: int = 0
    max_angle: int = 135


@app.get("/health")
async def health():
    return {"status": "ok", "service": "sarathi-engine"}


@app.get("/", response_class=HTMLResponse)
async def serve_web_terminal():
    return WEB_HTML_PATH.read_text(encoding="utf-8")


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)


@app.post("/reset-style")
async def reset_style():
    get_engine().reset_session()
    return {"status": "ok", "vibe_label": "Friendly Mode"}


@app.post("/chat-voice")
async def chat_voice(
    file: UploadFile = File(...),
    persona: Optional[str] = Form(default=None),
    voice: Optional[str] = Form(default=None),
    mirror_enabled: Optional[bool] = Form(default=None),
    include_timeline: bool = Form(default=False),
):
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as raw_tmp:
        raw_tmp.write(await file.read())
        raw_path = raw_tmp.name

    try:
        engine = get_engine()
        result = engine.process_audio_file(
            raw_audio_path=raw_path,
            persona_override=persona,
            voice_override=voice,
            mirror_enabled=mirror_enabled,
            include_timeline=include_timeline,
        )
        if "error" not in result:
            print(f"You: {result['transcript']} [Vibe={result['vibe_label']}]")
            print(f"SARATHI [{result['emotion']}] (1-Written):   {result['written_reply']}")
            print(f"SARATHI [{result['emotion']}] (3-Final-TTS): {result['tagged_reply']}")
            print(f"[Latency]: {result['latency_sec']}")
        return result
    except Exception as exc:
        print(f"[Pipeline Error]: {exc}")
        return {"error": str(exc)}
    finally:
        Path(raw_path).unlink(missing_ok=True)


@app.post("/v1/chat-text")
async def v1_chat_text(req: ChatTextRequest):
    engine = get_engine()
    return engine.process_text_turn(
        transcript=req.text,
        persona_override=req.persona,
        voice_override=req.voice,
        mirror_enabled=req.mirror_enabled,
        include_timeline=req.include_timeline,
    )


@app.post("/v1/spoken-kannada")
async def v1_spoken_kannada(req: SpokenKannadaRequest):
    """Standalone endpoint: converts written Kannada into natural talking Kannada (ಆಡುಭಾಷೆ)."""
    engine = get_engine()
    style = {
        "register": req.register,
        "address": req.address,
        "code_mix": req.code_mix,
        "label": "Custom",
    }
    spoken = engine.to_spoken_kannada(
        written_text=req.text,
        emotion=req.emotion,
        style=style,
        use_llm=req.use_llm,
    )
    return {"written": req.text, "spoken_tagged": spoken}


@app.post("/v1/speak")
async def v1_speak(req: SpeakRequest):
    """Standalone endpoint: synthesizes VQ-tagged Kannada text into WAV + visemes."""
    engine = get_engine()
    return engine.speak(
        tagged_text=req.tagged_text,
        voice_override=req.voice,
        include_timeline=req.include_timeline,
    )


@app.post("/v1/visemes")
async def v1_visemes(req: VisemeRequest):
    """Standalone endpoint: maps Kannada text to smoothed 0°-135° servo angles."""
    return {
        "visemes": build_kannada_viseme_sequence(req.text, req.min_angle, req.max_angle),
        "servo_timeline": generate_smoothed_servo_timeline(
            req.text,
            duration_sec=req.duration_sec,
            step_ms=req.step_ms,
            min_angle=req.min_angle,
            max_angle=req.max_angle,
        ),
    }
