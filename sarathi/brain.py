"""Stage 1: Gemini conversational brain with customizable persona & structured emotion JSON."""

import json
import re
from typing import Dict, List, Optional, Tuple

from .config import DEFAULT_BRAIN_PROMPT, VALID_EXPRESSIONS


class GeminiBrain:
    """Conversational LLM brain that outputs (emotion, plain_kannada_reply)."""

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-3.5-flash-lite",
        system_prompt: str = DEFAULT_BRAIN_PROMPT,
        max_history_turns: int = 6,
    ):
        from google import genai
        from google.genai import types

        self._types = types
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.system_prompt = system_prompt
        self.max_history_turns = max_history_turns

    def generate_reply(
        self,
        transcript: str,
        history: List[Dict[str, str]],
        style: Optional[Dict[str, str]] = None,
        override_prompt: Optional[str] = None,
    ) -> Tuple[str, str]:
        types = self._types
        contents = []
        for turn in history[-self.max_history_turns:]:
            role = "user" if turn["role"] == "user" else "model"
            contents.append(types.Content(role=role, parts=[types.Part.from_text(text=turn["content"])]))

        if style:
            user_payload = (
                f"[STYLE TO MIRROR -> register: {style.get('register', 'friendly_casual')}, "
                f"address_word: '{style.get('address') or 'none'}', "
                f"code_mix: {style.get('code_mix', 'spoken_kannada')}]\n"
                f"User: {transcript}"
            )
        else:
            user_payload = transcript

        contents.append(types.Content(role="user", parts=[types.Part.from_text(text=user_payload)]))

        response = self.client.models.generate_content(
            model=self.model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=override_prompt or self.system_prompt,
                temperature=0.75,
                max_output_tokens=320,
                response_mime_type="application/json",
            ),
        )

        raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", response.text.strip(), flags=re.DOTALL).strip()
        try:
            data = json.loads(raw_text)
            emotion = str(data.get("emotion", "curious")).lower().strip()
            reply = str(data.get("reply", "")).strip()
            if emotion not in VALID_EXPRESSIONS:
                emotion = "curious"
            if reply:
                return emotion, reply
        except Exception:
            pass
        return "curious", raw_text
