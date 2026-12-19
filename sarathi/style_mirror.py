"""Live Style & Vibe Mirroring Engine for Kannada and Kanglish conversations."""

import re
from typing import Dict, List


KN_L = "(?<![\u0C80-\u0CFF])"
KN_R = "(?![\u0C80-\u0CFF])"

STYLE_PROFILES: List[Dict] = [
    {"id": "macha", "address": "ಮಚ್ಚಾ", "register": "buddy_slang", "code_mix": "spoken_kannada", "label": "ಮಚ್ಚಾ Mode",
     "kn": ["ಮಚ್ಚಾ", "ಮಚ್ಚ", "ಮಚಾ"], "en": ["macha", "machaa", "machha"]},
    {"id": "maga",  "address": "ಮಗಾ",  "register": "buddy_slang", "code_mix": "spoken_kannada", "label": "ಮಗಾ Mode",
     "kn": ["ಮಗಾ"], "en": ["maga", "magaa"]},
    {"id": "bro",   "address": "ಬ್ರೋ",  "register": "buddy_slang", "code_mix": "kanglish",       "label": "ಬ್ರೋ Mode",
     "kn": ["ಬ್ರೋ", "ಬ್ರದರ್"], "en": ["bro", "bruh", "brother"]},
    {"id": "dude",  "address": "ಡ್ಯೂಡ್", "register": "buddy_slang", "code_mix": "kanglish",       "label": "ಡ್ಯೂಡ್ Mode",
     "kn": ["ಡ್ಯೂಡ್"], "en": ["dude", "buddy", "man"]},
    {"id": "guru",  "address": "ಗುರು",  "register": "buddy_slang", "code_mix": "spoken_kannada", "label": "ಗುರು Mode",
     "kn": ["ಗುರು", "ಗುರೂ"], "en": ["guru"]},
    {"id": "boss",  "address": "ಬಾಸ್",  "register": "buddy_slang", "code_mix": "kanglish",       "label": "ಬಾಸ್ Mode",
     "kn": ["ಬಾಸ್"], "en": ["boss"]},
    {"id": "kano",  "address": "ಕಣೋ",  "register": "buddy_slang", "code_mix": "spoken_kannada", "label": "ಕಣೋ Mode",
     "kn": ["ಕಣೋ", "ಕಣೇ"], "en": ["kano", "kane"]},
    {"id": "anna",  "address": "ಅಣ್ಣ",  "register": "friendly_casual", "code_mix": "spoken_kannada", "label": "ಅಣ್ಣ Mode",
     "kn": ["ಅಣ್ಣ", "ಅಣ್ಣಾ"], "en": ["anna"]},
    {"id": "akka",  "address": "ಅಕ್ಕ",  "register": "friendly_casual", "code_mix": "spoken_kannada", "label": "ಅಕ್ಕ Mode",
     "kn": ["ಅಕ್ಕ", "ಅಕ್ಕಾ"], "en": ["akka"]},
    {"id": "sir",   "address": "ಸರ್",   "register": "friendly_respectful", "code_mix": "spoken_kannada", "label": "Respectful (ಸರ್)",
     "kn": ["ಸರ್", "ಸಾರ್", "ಗುರುಗಳೇ"], "en": ["sir"]},
    {"id": "madam", "address": "ಮೇಡಂ", "register": "friendly_respectful", "code_mix": "spoken_kannada", "label": "Respectful (ಮೇಡಂ)",
     "kn": ["ಮೇಡಂ", "ಮ್ಯಾಮ್"], "en": ["madam", "mam", "ma'am"]},
]

for _sp in STYLE_PROFILES:
    _parts = []
    if _sp["kn"]:
        _parts.append(KN_L + "(?:" + "|".join(map(re.escape, _sp["kn"])) + ")" + KN_R)
    if _sp["en"]:
        _parts.append(r"\b(?:" + "|".join(map(re.escape, _sp["en"])) + r")\b")
    _sp["regex"] = re.compile("|".join(_parts), flags=re.IGNORECASE)

# Matches "ಹಾಯ್ ಮಗ" / "ಏನ್ ಮಗ" while avoiding possessive "ನನ್ನ ಮಗ" (my son)
MAGA_SHORT_RE = re.compile(r"(?<!ನನ್ನ\s)(?<!ಅವನ\s)(?<!ಅವಳ\s)" + KN_L + "ಮಗ" + KN_R)

CASUAL_MARKERS = [
    "ನೀನು", "ನೀನ್", "ಹೇಳು", "ಮಾಡು", "ಕೊಡು", "ನೋಡು", "ಬಾ", "ಹೋಗು", "ಬಾರೋ",
    "ಆಗ್ತ್ಯಾ", "ಆಗ್ತೀಯಾ", "ಇದ್ಯಾ", "ಇದೀಯಾ", "ಬೈತಿದ್ದೆ", "ಬೈತಿದೆಯಲ್ಲ",
    "ಯಾಕ್", "ಯಾಕೋ", "ಲೇ", "ಹೇಳ್ತ್ಯಾ", "ಮಾಡ್ತ್ಯಾ",
]
RESPECTFUL_MARKERS = [
    "ನೀವು", "ಹೇಳಿ", "ಮಾಡಿ", "ಕೊಡಿ", "ನೋಡಿ", "ಬನ್ನಿ", "ಹೋಗಿ",
    "ಇದ್ದೀರಾ", "ಆಗ್ತೀರಾ", "ತಾವು",
]
KANGLISH_HINTS = [
    "ಹಾಯ್", "ಹೇ", "ವಾಟ್", "ಓಕೆ", "ಚಿಲ್", "ಕೂಲ್", "ಸೂಪರ್", "ಫ್ರೆಂಡ್ಸ್",
    "ಸೀರಿಯಸ್", "ಟೈಮ್", "ಫೀಲ್", "ಪ್ಲೀಸ್", "ಥ್ಯಾಂಕ್ಸ್", "ವೈಬ್",
]

CASUAL_RE = re.compile(KN_L + "(" + "|".join(map(re.escape, CASUAL_MARKERS)) + ")" + KN_R)
RESPECTFUL_RE = re.compile(KN_L + "(" + "|".join(map(re.escape, RESPECTFUL_MARKERS)) + ")" + KN_R)
KANGLISH_KN_RE = re.compile(KN_L + "(" + "|".join(map(re.escape, KANGLISH_HINTS)) + ")" + KN_R)

DEFAULT_STYLE: Dict[str, str] = {
    "address": "",
    "register": "friendly_casual",
    "code_mix": "spoken_kannada",
    "label": "Friendly Mode",
}


class StyleMirrorEngine:
    """Tracks and mirrors the user's slang, formality, and Kanglish level across turns."""

    def __init__(self):
        self._state: Dict[str, str] = dict(DEFAULT_STYLE)

    @property
    def current_style(self) -> Dict[str, str]:
        return dict(self._state)

    def reset(self) -> Dict[str, str]:
        self._state = dict(DEFAULT_STYLE)
        return self.current_style

    def update(self, user_text: str) -> Dict[str, str]:
        matched_profile = None
        for sp in STYLE_PROFILES:
            if sp["regex"].search(user_text):
                matched_profile = sp
                break

        if not matched_profile and MAGA_SHORT_RE.search(user_text):
            matched_profile = next(sp for sp in STYLE_PROFILES if sp["id"] == "maga")

        has_casual = bool(CASUAL_RE.search(user_text))
        has_respect = bool(RESPECTFUL_RE.search(user_text))
        has_english = bool(re.search(r"[a-zA-Z]{2,}", user_text)) or bool(KANGLISH_KN_RE.search(user_text))

        if matched_profile:
            self._state["address"] = matched_profile["address"]
            self._state["register"] = matched_profile["register"]
            self._state["label"] = matched_profile["label"]
            self._state["code_mix"] = (
                "kanglish" if (has_english or matched_profile["code_mix"] == "kanglish") else "spoken_kannada"
            )
        else:
            if has_respect and not has_casual:
                self._state["address"] = ""
                self._state["register"] = "friendly_respectful"
                self._state["label"] = "Respectful Mode"
            elif has_casual and self._state["register"] == "friendly_respectful":
                self._state["address"] = ""
                self._state["register"] = "friendly_casual"
                self._state["label"] = "Friendly Casual"
            if has_english:
                self._state["code_mix"] = "kanglish"

        return self.current_style
