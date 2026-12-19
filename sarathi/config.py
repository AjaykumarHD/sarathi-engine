"""Configuration, constants, and Vocal Intelligence (VQ) DSP profiles for SARATHI."""

from dataclasses import dataclass, field
import os
from typing import Dict, Optional


VALID_EXPRESSIONS = [
    "curious", "happy", "excited", "laughing", "confused", "surprised",
    "sad", "crying", "angry", "irritated", "scared", "confident",
    "pensive", "tired", "shy", "loving", "calm",
]

# Friendly cartoon-companion DSP profiles (semitones, tempo, volume, ffmpeg EQ)
DEFAULT_VQ_DSP_PROFILES: Dict[str, Dict[str, Optional[object]]] = {
    "Default":        {"semitones":  1.5, "speed": 1.04, "volume": 1.02, "eq": "equalizer=f=3000:t=q:w=1.5:g=1.8"},
    "ChestVoice":     {"semitones":  0.4, "speed": 0.99, "volume": 1.05, "eq": "equalizer=f=250:t=q:w=1.2:g=2"},
    "MiddleVoice":    {"semitones":  2.0, "speed": 1.06, "volume": 1.05, "eq": "equalizer=f=3200:t=q:w=1.5:g=2"},
    "HeadVoice":      {"semitones":  2.8, "speed": 1.03, "volume": 0.97, "eq": "equalizer=f=4500:t=q:w=1.5:g=1.8"},
    "FastExcited":    {"semitones":  2.4, "speed": 1.12, "volume": 1.07, "eq": "equalizer=f=3200:t=q:w=1.4:g=2"},
    "SlowThoughtful": {"semitones":  1.0, "speed": 0.94, "volume": 0.98, "eq": None},
    "ProjectLoud":    {"semitones":  1.5, "speed": 1.03, "volume": 1.18, "eq": "equalizer=f=2200:t=q:w=1.5:g=2"},
    "PullInSoft":     {"semitones":  1.8, "speed": 0.96, "volume": 0.76, "eq": "lowpass=f=4200"},
    "CharChild":      {"semitones":  3.8, "speed": 1.08, "volume": 1.04, "eq": "equalizer=f=3500:t=q:w=1.5:g=2.2"},
    "CharStrict":     {"semitones":  0.0, "speed": 1.00, "volume": 1.12, "eq": "equalizer=f=1800:t=q:w=1.2:g=2"},
    "CharCalmElder":  {"semitones": -0.5, "speed": 0.92, "volume": 1.00, "eq": "equalizer=f=200:t=q:w=1.0:g=2.2"},
}

DEFAULT_PAUSE_TAGS_MS: Dict[str, int] = {
    "ProcessPause": 260,
    "SuspensePause": 520,
}

DEFAULT_BRAIN_PROMPT = """
You are SARATHI, a warm, witty, relatable Kannada robot companion who mirrors the user's speaking style so they feel like they are talking to their own kind of person.
Understand Kannada, English, and Kanglish.
- For normal conversation: respond naturally in Kannada in 1 to 2 short, lively sentences (never robotic or preachy).
- If asked for a story, joke, or explanation: share an engaging short Kannada story or answer (4 to 7 sentences).
- Match the user's vibe/style hint provided in the message (e.g., if they say "hi bro" or "hi macha", greet back warmly with the same buddy energy; if respectful, reply warmly and politely).
- Output clean plain Kannada text only (do NOT add <...> voice tags here — Stage 2 adds voice tags).

CRITICAL OUTPUT FORMAT:
Respond ONLY with a valid JSON object with exactly two keys:
1. "emotion": ONE expression from:
   "curious", "happy", "excited", "laughing", "confused", "surprised", "sad", "crying", "angry", "irritated", "scared", "confident", "pensive", "tired", "shy", "loving", "calm"
2. "reply": Your Kannada reply text (plain, no tags).
"""


@dataclass
class SarathiConfig:
    """Central runtime configuration for the reusable SARATHI voice engine."""

    gnani_api_key: str = field(default_factory=lambda: os.getenv("GNANI_API_KEY", ""))
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    voice_name: str = field(default_factory=lambda: os.getenv("SARATHI_VOICE", "Shivani"))
    tts_model: str = field(default_factory=lambda: os.getenv("SARATHI_TTS_MODEL", "timbre-v3.0"))
    gemini_model: str = field(default_factory=lambda: os.getenv("SARATHI_GEMINI_MODEL", "gemini-3.5-flash-lite"))
    enable_spoken_pipeline: bool = True
    enable_style_mirroring: bool = True
    target_sample_rate: int = 24000
    max_history_turns: int = 6
    brain_system_prompt: str = DEFAULT_BRAIN_PROMPT
    audio_temp_dir: str = field(default_factory=lambda: os.getenv("SARATHI_AUDIO_DIR", "/tmp/sarathi_web_audio"))
    vq_profiles: Dict[str, Dict[str, Optional[object]]] = field(
        default_factory=lambda: {k: dict(v) for k, v in DEFAULT_VQ_DSP_PROFILES.items()}
    )
    pause_tags_ms: Dict[str, int] = field(default_factory=lambda: dict(DEFAULT_PAUSE_TAGS_MS))

    def validate(self) -> None:
        if not self.gnani_api_key:
            raise ValueError("Missing GNANI_API_KEY. Set it in .env or pass it in SarathiConfig.")
        if not self.gemini_api_key:
            raise ValueError("Missing GEMINI_API_KEY. Set it in .env or pass it in SarathiConfig.")
