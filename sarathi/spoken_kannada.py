"""Stage 2 & 3: Written Kannada (ಗ್ರಾಂಥಿಕ) -> Talking Kannada (ಆಡುಭಾಷೆ) Converter."""

import re
from typing import Dict, Optional

from .style_mirror import DEFAULT_STYLE, KN_L, KN_R


SPOKEN_KANNADA_PROMPT = """
You are a native Karnataka spoken-Kannada (ಆಡುಭಾಷೆ) dialogue director for a companion robot named SARATHI.
Your #1 job is MIRRORING: make SARATHI sound like the exact same kind of person who is talking to it!

STRICT MIRRORING & TALKING-KANNADA RULES:
1. MIRROR THE USER'S EXACT ADDRESS & VIBE (CRITICAL):
   - You will receive `MIRROR_ADDRESS`, `REGISTER`, and `CODE_MIX`.
   - If `MIRROR_ADDRESS` is provided (e.g. "ಬ್ರೋ", "ಡ್ಯೂಡ್", "ಮಚ್ಚಾ", "ಮಗಾ", "ಗುರು", "ಬಾಸ್", "ಸರ್", "ಮೇಡಂ"):
     * Naturally weave THAT EXACT WORD into SARATHI's reply once (usually near the start or end) so it mirrors the user!
     * Examples:
       - User: "ಹಾಯ್ ಬ್ರೋ" (MIRROR_ADDRESS=ಬ್ರೋ) -> "<MiddleVoice> ಹಾಯ್ ಬ್ರೋ! ಹೇಳು ಬ್ರೋ, ಏನ್ ಸಮಾಚಾರ?"
       - User: "Hi dude, what's up" (MIRROR_ADDRESS=ಡ್ಯೂಡ್) -> "<MiddleVoice> ಹೇ ಡ್ಯೂಡ್! ನಾನ್ ಫುಲ್ ಚಿಲ್, ನೀನ್ ಹೇಳು ಡ್ಯೂಡ್!"
       - User: "ಹಾಯ್ ಮಚ್ಚಾ" (MIRROR_ADDRESS=ಮಚ್ಚಾ) -> "<MiddleVoice> ಹಾಯ್ ಮಚ್ಚಾ! ಹೇಳು ಮಚ್ಚಾ, ಏನ್ ನಡೀತಿದೆ?"
       - User: "ಏನ್ ಮಗಾ" (MIRROR_ADDRESS=ಮಗಾ) -> "<MiddleVoice> ಹೇ ಮಗಾ! ಫುಲ್ ಮಜಾ, ನೀನ್ ಹೇಳು!"
     * NEVER use a DIFFERENT slang word (e.g., if user said "ಬ್ರೋ", do NOT call them "ಮಚ್ಚಾ").
     * Do NOT spam the slang word 3-4 times; 1 natural use (or 2 max in a short greeting) feels real and human.
2. SOUND LIKE TALKING, NOT READING (ಆಡುಭಾಷೆ):
   - "ಸ್ನೇಹಿತರು" -> "ಫ್ರೆಂಡ್ಸ್" | "ಒಳ್ಳೆಯ" -> "ಒಳ್ಳೆ" | "ಸುಮ್ಮನೆ" -> "ಸುಮ್ನೆ" | "ಯಾವಾಗಲೂ" -> "ಯಾವಾಗ್ಲೂ"
   - "ನಾವಿಬ್ಬರೂ" -> "ನಾವಿಬ್ರೂ" | "ಕೇಳುವುದಿಲ್ಲ" -> "ಕೇಳಲ್ಲ" | "ಮಾಡುವುದಿಲ್ಲ" -> "ಮಾಡಲ್ಲ"
   - "ನಾಟಕವಾಡಿದೆ" -> "ನಾಟಕ ಮಾಡ್ದೆ" | "ಕೊಟ್ಟರೂ" -> "ಕೊಟ್ರೂ" | "ಆದರೂ" -> "ಆದ್ರೂ"
   - If `CODE_MIX` is "kanglish": use natural everyday English loanwords written in Kannada script (ಹಾಯ್, ಓಕೆ, ಚಿಲ್, ಸೂಪರ್, ಕೂಲ್, ವೈಬ್, ಸೀರಿಯಸ್, ಫ್ರೆಂಡ್ಸ್).
3. MATCH REGISTER STRICTLY:
   - `buddy_slang` or `friendly_casual`: keep EVERY verb casual buddy-style (ಹೇಳು, ಬಿಡು, ನೋಡು, ಮಾಡು — NEVER mix casual slang with formal "ಬಿಡಿ"/"ಹೇಳಿ").
   - `friendly_respectful`: warm, polite spoken Kannada (ಹೇಳಿ, ಬಿಡಿ, ನೋಡಿ — NEVER use buddy slang like ಕಣೋ/ಮಚ್ಚಾ/ಬ್ರೋ).
4. VOICE TAGS (UNBROKEN NATURAL FLOW):
   - Gnani native tags (1 to 2 max): <Giggle>, <Laugh>, <Excited>, <Whispers>, <Sigh>, <Slow>, <Pauses>, <Exhales>, <Shouting>
   - Custom VQ tags: <MiddleVoice>, <HeadVoice>, <ChestVoice>, <FastExcited>, <SlowThoughtful>, <PullInSoft>, <ProjectLoud>, <ProcessPause>, <SuspensePause>, <CharChild>, <CharStrict>, <CharCalmElder>
   - For SHORT replies (1-2 sentences): place AT MOST ONE custom VQ tag at the very start (no mid-sentence <ProcessPause>).
   - For STORIES (4+ sentences): switch custom VQ tags only for character changes or dramatic reveals.
5. Output ONLY the final tagged spoken Kannada text. No quotes, no JSON, no explanations.
"""

SPOKEN_REPLACEMENTS: Dict[str, str] = {
    "ಕೇಳುವುದಿಲ್ಲ": "ಕೇಳಲ್ಲ",
    "ಮಾಡುವುದಿಲ್ಲ": "ಮಾಡಲ್ಲ",
    "ಹೇಳುವುದಿಲ್ಲ": "ಹೇಳಲ್ಲ",
    "ಹೋಗುವುದಿಲ್ಲ": "ಹೋಗಲ್ಲ",
    "ಬರುವುದಿಲ್ಲ": "ಬರಲ್ಲ",
    "ತಿನ್ನುವುದಿಲ್ಲ": "ತಿನ್ನಲ್ಲ",
    "ಕೊಡುವುದಿಲ್ಲ": "ಕೊಡಲ್ಲ",
    "ನೋಡುವುದಿಲ್ಲ": "ನೋಡಲ್ಲ",
    "ಗೊತ್ತಾಗುವುದಿಲ್ಲ": "ಗೊತ್ತಾಗಲ್ಲ",
    "ತಿಳಿಯುವುದಿಲ್ಲ": "ಗೊತ್ತಾಗಲ್ಲ",
    "ಆಗುವುದಿಲ್ಲ": "ಆಗಲ್ಲ",
    "ಸಿಗುವುದಿಲ್ಲ": "ಸಿಗಲ್ಲ",
    "ಇರುವುದಿಲ್ಲ": "ಇರಲ್ಲ",
    "ಕಲಿತ ಹಾಗೆ": "ಕಲಿತಂಗ್",
    "ಮಾಡಿದ ಹಾಗೆ": "ಮಾಡಿದಂಗ್",
    "ಹೇಳಿದ ಹಾಗೆ": "ಹೇಳಿದಂಗ್",
    "ನಾಟಕವಾಡುತ್ತಿದ್ದೇನೆ": "ನಾಟಕ ಮಾಡ್ತಿದ್ದೀನಿ",
    "ನಾಟಕವಾಡಿದೆ": "ನಾಟಕ ಮಾಡ್ದೆ",
    "ಸ್ನೇಹಿತರು": "ಫ್ರೆಂಡ್ಸ್",
    "ಸ್ನೇಹಿತ": "ಫ್ರೆಂಡ್",
    "ಒಳ್ಳೆಯ": "ಒಳ್ಳೆ",
    "ಸುಮ್ಮನೆ": "ಸುಮ್ನೆ",
    "ಯಾವಾಗಲೂ": "ಯಾವಾಗ್ಲೂ",
    "ನಾವಿಬ್ಬರೂ": "ನಾವಿಬ್ರೂ",
    "ಕೊಟ್ಟರೂ": "ಕೊಟ್ರೂ",
    "ಹೇಳಿದರೂ": "ಹೇಳಿದ್ರೂ",
    "ಮಾಡಿದರೂ": "ಮಾಡಿದ್ರೂ",
    "ಹೋದರೂ": "ಹೋದ್ರೂ",
    "ಬಂದರೂ": "ಬಂದ್ರೂ",
    "ಆದರೂ": "ಆದ್ರೂ",
    "ಇದರಿಂದ": "ಇದ್ರಿಂದ",
    "ಅದರಿಂದ": "ಅದ್ರಿಂದ",
    "ಅವರಿಗೆ": "ಅವ್ರಿಗೆ",
    "ಅವರು": "ಅವ್ರು",
    "ಅವರ": "ಅವ್ರ",
    "ಹಾಗಾದರೆ": "ಹಾಗಿದ್ರೆ",
    "ಯಾಕಂದರೆ": "ಯಾಕಂದ್ರೆ",
    "ಏಕೆಂದರೆ": "ಯಾಕಂದ್ರೆ",
    "ಅಂದರೆ": "ಅಂದ್ರೆ",
    "ಹಾಗೆಯೇ": "ಹಾಗೇ",
    "ಈಗಲೇ": "ಈಗ್ಲೇ",
    "ನಿಜವಾಗಿಯೂ": "ನಿಜ್ವಾಗ್ಲೂ",
    "ಖಂಡಿತವಾಗಿಯೂ": "ಖಂಡಿತ",
    "ಸಂಪೂರ್ಣವಾಗಿ": "ಪೂರ್ತಿ",
    "ಮಾತನಾಡುತ್ತಿದ್ದೇನೆ": "ಮಾತಾಡ್ತಿದ್ದೀನಿ",
    "ಮಾತನಾಡೋಣ": "ಮಾತಾಡೋಣ",
    "ಮಾತನಾಡು": "ಮಾತಾಡು",
    "ಮಾಡುತ್ತಿದ್ದೇನೆ": "ಮಾಡ್ತಿದ್ದೀನಿ",
    "ಹೇಳುತ್ತಿದ್ದೇನೆ": "ಹೇಳ್ತಿದ್ದೀನಿ",
    "ಕೇಳುತ್ತಿದ್ದೇನೆ": "ಕೇಳ್ತಿದ್ದೀನಿ",
    "ಬರುತ್ತಿದ್ದೇನೆ": "ಬರ್ತಿದ್ದೀನಿ",
    "ಹೋಗುತ್ತಿದ್ದೇನೆ": "ಹೋಗ್ತಿದ್ದೀನಿ",
    "ಆಗುತ್ತಿದೆ": "ಆಗ್ತಿದೆ",
    "ಮಾಡುತ್ತಿದೆ": "ಮಾಡ್ತಿದೆ",
    "ನಡೆಯುತ್ತಿದೆ": "ನಡೀತಿದೆ",
    "ಅನಿಸುತ್ತದೆ": "ಅನ್ಸುತ್ತೆ",
    "ಕಾಣಿಸುತ್ತದೆ": "ಕಾಣ್ಸುತ್ತೆ",
    "ಆಗುತ್ತದೆ": "ಆಗುತ್ತೆ",
    "ಮಾಡುತ್ತದೆ": "ಮಾಡುತ್ತೆ",
    "ಬರುತ್ತದೆ": "ಬರುತ್ತೆ",
    "ಹೋಗುತ್ತದೆ": "ಹೋಗುತ್ತೆ",
    "ತಿಳಿದಿದೆ": "ಗೊತ್ತಿದೆ",
    "ತಿಳಿದಿಲ್ಲ": "ಗೊತ್ತಿಲ್ಲ",
    "ಆಯಿತು": "ಆಯ್ತು",
    "ಹೋಯಿತು": "ಹೋಯ್ತು",
    "ಬೇಸರವಾಗಿದೆ": "ಬೇಜಾರಾಗಿದೆ",
    "ಬೇಸರ": "ಬೇಜಾರ್",
    "ಸಂತೋಷವಾಗಿದೆ": "ಖುಷಿಯಾಗಿದೆ",
    "ಸಂತೋಷ": "ಖುಷಿ",
    "ನನ್ನನ್ನು": "ನನ್ನನ್ನ",
    "ಅದನ್ನು": "ಅದನ್ನ",
    "ಇದನ್ನು": "ಇದನ್ನ",
}

_SORTED_KEYS = sorted(SPOKEN_REPLACEMENTS.keys(), key=len, reverse=True)
SPOKEN_DICT_RE = re.compile(KN_L + "(" + "|".join(map(re.escape, _SORTED_KEYS)) + ")" + KN_R)
KN_CHARS = "[\u0C80-\u0CFF]+"


def strip_voice_tags(text: str) -> str:
    """Removes all <...> voice/prosody tags for clean display & viseme mapping."""
    clean = re.sub(r"<[^>]+>", "", text).strip()
    return re.sub(r"\s+", " ", clean)


def apply_spoken_kannada_rules(tagged_text: str, register: str = "friendly_casual") -> str:
    """Deterministic written -> spoken Kannada normalizer applied strictly outside <...> tags."""
    parts = re.split(r"(<[^>]+>)", tagged_text)
    out = []
    for part in parts:
        if part.startswith("<") and part.endswith(">"):
            out.append(part)
            continue

        part = SPOKEN_DICT_RE.sub(lambda m: SPOKEN_REPLACEMENTS[m.group(1)], part)
        part = re.sub(f"({KN_CHARS})ುವುದಿಲ್ಲ{KN_R}", r"\1ಲ್ಲ", part)
        part = re.sub(f"({KN_CHARS})ುವುದಕ್ಕೆ{KN_R}", r"\1ೋಕೆ", part)
        part = re.sub(f"({KN_CHARS})ುವುದು{KN_R}", r"\1ೋದು", part)

        if register in ("buddy_slang", "friendly_casual"):
            part = re.sub(
                KN_L + r"(ಹೌದು|ಆಯ್ತು|ಇರೋಣ|ಸರಿ|ಇರ್ಲಿ|ಹೋಗ್ಲಿ|ಮಾಡೋಣ|ನೋಡೋಣ)\s+ಬಿಡಿ" + KN_R,
                r"\1 ಬಿಡು",
                part,
            )
            part = re.sub(r"ಬಿಡಿ(?=[!.?,]|$)", "ಬಿಡು", part)

        out.append(part)

    result = "".join(out)
    return re.sub(r"\s+", " ", result).strip()


class SpokenKannadaConverter:
    """Standalone reusable module to convert written Kannada into natural talking Kannada."""

    def __init__(self, api_key: str, model: str = "gemini-3.5-flash-lite"):
        from google import genai
        from google.genai import types

        self._types = types
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def convert(
        self,
        written_text: str,
        emotion: str = "happy",
        user_transcript: str = "",
        style: Optional[Dict[str, str]] = None,
        use_llm: bool = True,
    ) -> str:
        active_style = style or DEFAULT_STYLE
        register = active_style.get("register", "friendly_casual")

        if not use_llm:
            return apply_spoken_kannada_rules(written_text, register=register)

        types = self._types
        payload = (
            f"USER SAID: {user_transcript or '(direct text conversion)'}\n"
            f"MIRROR_ADDRESS: {active_style.get('address') or 'NONE'}\n"
            f"REGISTER: {register}\n"
            f"CODE_MIX: {active_style.get('code_mix', 'spoken_kannada')}\n"
            f"EMOTION: {emotion}\n"
            f"WRITTEN KANNADA REPLY: {written_text}\n\n"
            "Rewrite into natural talking Kannada mirroring the user's exact style, with appropriate tags:"
        )
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=[types.Content(role="user", parts=[types.Part.from_text(text=payload)])],
                config=types.GenerateContentConfig(
                    system_instruction=SPOKEN_KANNADA_PROMPT,
                    temperature=0.68,
                    max_output_tokens=420,
                ),
            )
            spoken = response.text.strip()
            spoken = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", spoken, flags=re.DOTALL).strip()
            spoken = spoken.strip('"').strip("'")
            base_text = spoken if spoken else written_text
        except Exception as err:
            print(f"[SpokenKannadaConverter error, falling back to rules]: {err}")
            base_text = written_text

        return apply_spoken_kannada_rules(base_text, register=register)
