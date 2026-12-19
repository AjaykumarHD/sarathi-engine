"""Example: Reusing SARATHI's modular pipeline in another Python app or robot project."""

import os
from dotenv import load_dotenv
from sarathi import SarathiConfig, SarathiVoiceEngine

load_dotenv()

custom_config = SarathiConfig(
    gnani_api_key=os.getenv("GNANI_API_KEY", ""),
    gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
    voice_name="Shivani",
    brain_system_prompt="""
    You are a warm, clear Kannada personal assistant. Explain answers in 2 short everyday Kannada sentences.
    Respond ONLY with valid JSON: {"emotion": "happy"|"calm"|"curious", "reply": "..."}
    """,
)

engine = SarathiVoiceEngine(custom_config)

# 1. Reuse ONLY the Written -> Talking Kannada converter:
formal = "ನೀವು ಈ ತಿಂಗಳು ಒಳ್ಳೆಯ ಉಳಿತಾಯ ಮಾಡಿದ್ದೀರಿ. ಆದರೆ ಮುಂದಿನ ತಿಂಗಳು ಸ್ವಲ್ಪ ಗಮನ ಕೊಡುವುದು ಒಳ್ಳೆಯದು."
talking = engine.to_spoken_kannada(formal, emotion="happy")
print("Talking Kannada:", talking)

# 2. Reuse the full text -> spoken Kannada -> VQ-DSP audio + 0°-135° servo timeline:
turn = engine.process_text_turn("ಹಾಯ್ ಬ್ರೋ, ಇವತ್ತು ಏನ್ ಸ್ಪೆಷಲ್?", include_timeline=True)
print("Vibe:", turn["vibe_label"], "| Emotion:", turn["emotion"])
print("Reply:", turn["reply"])
print("First 5 servo keyframes:", turn["servo_timeline"][:5])
