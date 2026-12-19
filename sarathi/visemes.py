"""Kannada Unicode Phoneme-to-Angle (Viseme) Engine for smooth 0°-135° servo lip-sync."""

import re
from typing import Dict, List


KANNADA_VISEME_MAP: Dict[str, int] = {
    # Wide Open (120°-135°): 'aa', 'au', 'ai'
    "ಆ": 135, "ಾ": 132, "ಔ": 125, "ೌ": 125, "ೈ": 120,
    # Medium Open (80°-110°): 'a', 'e', 'ee', 'ai'
    "ಅ": 90, "ಎ": 85, "ಏ": 92, "ಐ": 110, "ೆ": 82, "ೇ": 90,
    # Rounded / Half-Open (56°-64°): 'o', 'oo'
    "ಒ": 58, "ಓ": 64, "ೊ": 56, "ೋ": 62,
    # Narrow / Tight Vowels (26°-38°): 'i', 'ii', 'u', 'uu'
    "ಇ": 34, "ಈ": 36, "ಉ": 28, "ಊ": 30, "ಿ": 32, "ೀ": 34, "ು": 26, "ೂ": 28, "ಋ": 38, "ೃ": 38,
    # Bilabials / Lips Closed (0°-8°): 'p', 'ph', 'b', 'bh', 'm'
    "ಪ": 5, "ಫ": 8, "ಬ": 5, "ಭ": 8, "ಮ": 0,
    # Other Consonants (Mid-relaxed opening 34°-68°)
    "ಕ": 46, "ಖ": 48, "ಗ": 46, "ಘ": 48, "ಙ": 40,
    "ಚ": 42, "ಛ": 44, "ಜ": 42, "ಝ": 44, "ಞ": 40,
    "ಟ": 44, "ಠ": 46, "ಡ": 44, "ಢ": 46, "ಣ": 42,
    "ತ": 40, "ಥ": 42, "ದ": 40, "ಧ": 42, "ನ": 42,
    "ಯ": 48, "ರ": 44, "ಲ": 48, "ವ": 34, "ಶ": 40, "ಷ": 40, "ಸ": 38, "ಹ": 68, "ಳ": 48,
    # Pauses / Punctuation / Virama
    " ": 0, ",": 0, ".": 0, "!": 0, "?": 0, "\n": 0, "್": 10,
}


def build_kannada_viseme_sequence(text: str, min_angle: int = 0, max_angle: int = 135) -> List[Dict[str, object]]:
    """Converts clean Kannada/English text into a list of {char, angle} targets."""
    clean = re.sub(r"<[^>]+>", "", text)
    scale = (max_angle - min_angle) / 135.0
    seq: List[Dict[str, object]] = []

    for ch in clean:
        raw_angle = None
        if ch in KANNADA_VISEME_MAP:
            raw_angle = KANNADA_VISEME_MAP[ch]
        elif ch.isascii() and ch.isalpha():
            lc = ch.lower()
            if lc == "a":
                raw_angle = 125
            elif lc == "e":
                raw_angle = 85
            elif lc == "o":
                raw_angle = 60
            elif lc in ("i", "u"):
                raw_angle = 32
            elif lc in ("p", "b", "m"):
                raw_angle = 5
            else:
                raw_angle = 44

        if raw_angle is not None:
            mapped = int(round(min_angle + raw_angle * scale))
            seq.append({"char": ch, "angle": max(min_angle, min(max_angle, mapped))})

    return seq or [{"char": " ", "angle": min_angle}]


def generate_smoothed_servo_timeline(
    text: str,
    duration_sec: float,
    step_ms: int = 25,
    smoothing: float = 0.26,
    min_angle: int = 0,
    max_angle: int = 135,
) -> List[Dict[str, object]]:
    """
    Generates a smoothed time-indexed jaw trajectory usable by Python pyserial,
    ROS 2 nodes, ESP32 WebSockets, or any client without duplicating viseme logic.
    """
    seq = build_kannada_viseme_sequence(text, min_angle=min_angle, max_angle=max_angle)
    total_ms = max(step_ms, int(round(duration_sec * 1000)))
    timeline: List[Dict[str, object]] = []
    smoothed = float(min_angle)

    for t_ms in range(0, total_ms + 1, step_ms):
        progress = min(t_ms / total_ms, 1.0)
        idx = min(int(progress * len(seq)), len(seq) - 1)
        target = float(seq[idx]["angle"])
        smoothed += (target - smoothed) * smoothing
        timeline.append({
            "t_ms": t_ms,
            "char": seq[idx]["char"],
            "angle": int(round(smoothed)),
        })

    timeline.append({"t_ms": total_ms + step_ms, "char": " ", "angle": min_angle})
    return timeline
