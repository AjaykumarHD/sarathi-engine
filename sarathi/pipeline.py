"""End-to-end orchestrator for the reusable SARATHI Voice AI Engine."""

import base64
from pathlib import Path
import time
from typing import Any, Dict, List, Optional
import uuid

from .brain import GeminiBrain
from .config import SarathiConfig
from .spoken_kannada import SpokenKannadaConverter, strip_voice_tags
from .stt import SarathiSTT
from .style_mirror import StyleMirrorEngine
from .visemes import build_kannada_viseme_sequence, generate_smoothed_servo_timeline
from .vq_dsp import VQProsodyEngine


class SarathiVoiceEngine:
    """
    Plug-and-play Kannada Voice AI Pipeline:
      Audio/Text -> STT -> StyleMirror -> GeminiBrain -> SpokenKannada -> VQ-DSP+TTS -> Visemes
    """

    def __init__(self, config: Optional[SarathiConfig] = None):
        self.config = config or SarathiConfig()
        self.config.validate()

        self.work_dir = Path(self.config.audio_temp_dir)
        self.work_dir.mkdir(parents=True, exist_ok=True)

        self.stt = SarathiSTT(api_key=self.config.gnani_api_key)
        self.style_mirror = StyleMirrorEngine()
        self.brain = GeminiBrain(
            api_key=self.config.gemini_api_key,
            model=self.config.gemini_model,
            system_prompt=self.config.brain_system_prompt,
            max_history_turns=self.config.max_history_turns,
        )
        self.spoken_converter = SpokenKannadaConverter(
            api_key=self.config.gemini_api_key,
            model=self.config.gemini_model,
        )
        self.vq_engine = VQProsodyEngine(
            api_key=self.config.gnani_api_key,
            voice_name=self.config.voice_name,
            tts_model=self.config.tts_model,
            target_sr=self.config.target_sample_rate,
            work_dir=str(self.work_dir),
            vq_profiles=self.config.vq_profiles,
            pause_tags_ms=self.config.pause_tags_ms,
        )
        self.history: List[Dict[str, str]] = []

    def reset_session(self) -> None:
        self.history.clear()
        self.style_mirror.reset()

    def to_spoken_kannada(
        self,
        written_text: str,
        emotion: str = "happy",
        user_transcript: str = "",
        style: Optional[Dict[str, str]] = None,
        use_llm: bool = True,
    ) -> str:
        """Reusable Stage 2+3 helper: Written Kannada -> Talking Kannada (ಆಡುಭಾಷೆ)."""
        return self.spoken_converter.convert(
            written_text=written_text,
            emotion=emotion,
            user_transcript=user_transcript,
            style=style or self.style_mirror.current_style,
            use_llm=use_llm,
        )

    def speak(
        self,
        tagged_text: str,
        voice_override: Optional[str] = None,
        include_timeline: bool = False,
    ) -> Dict[str, Any]:
        """Reusable Stage 4+5 helper: Synthesize VQ-tagged text to base64 WAV + Kannada visemes."""
        out_wav = self.work_dir / f"speak_{uuid.uuid4().hex[:8]}.wav"
        try:
            duration_sec = self.vq_engine.synthesize(
                tagged_text=tagged_text,
                output_wav_path=out_wav,
                voice_override=voice_override,
            )
            clean_text = strip_voice_tags(tagged_text)
            audio_b64 = base64.b64encode(out_wav.read_bytes()).decode("utf-8")
            result: Dict[str, Any] = {
                "reply": clean_text,
                "tagged_reply": tagged_text,
                "duration_sec": round(duration_sec, 3),
                "audio_base64": audio_b64,
                "visemes": build_kannada_viseme_sequence(clean_text),
            }
            if include_timeline:
                result["servo_timeline"] = generate_smoothed_servo_timeline(clean_text, duration_sec)
            return result
        finally:
            out_wav.unlink(missing_ok=True)

    def process_text_turn(
        self,
        transcript: str,
        persona_override: Optional[str] = None,
        voice_override: Optional[str] = None,
        mirror_enabled: Optional[bool] = None,
        spoken_pipeline_enabled: Optional[bool] = None,
        include_timeline: bool = False,
    ) -> Dict[str, Any]:
        """Runs the full pipeline starting from a text transcript."""
        t0 = time.perf_counter()
        use_mirror = self.config.enable_style_mirroring if mirror_enabled is None else mirror_enabled
        use_spoken = self.config.enable_spoken_pipeline if spoken_pipeline_enabled is None else spoken_pipeline_enabled

        style = self.style_mirror.update(transcript) if use_mirror else self.style_mirror.current_style

        emotion, written_reply = self.brain.generate_reply(
            transcript=transcript,
            history=self.history,
            style=style if use_mirror else None,
            override_prompt=persona_override,
        )
        t_brain = time.perf_counter()

        final_tagged = self.spoken_converter.convert(
            written_text=written_reply,
            emotion=emotion,
            user_transcript=transcript,
            style=style,
            use_llm=use_spoken,
        )
        t_spoken = time.perf_counter()

        clean_spoken = strip_voice_tags(final_tagged)
        self.history.extend([
            {"role": "user", "content": transcript},
            {"role": "assistant", "content": clean_spoken},
        ])

        speech_bundle = self.speak(
            tagged_text=final_tagged,
            voice_override=voice_override,
            include_timeline=include_timeline,
        )
        t_tts = time.perf_counter()

        return {
            "transcript": transcript,
            "emotion": emotion,
            "vibe_label": style["label"],
            "style": style,
            "written_reply": written_reply,
            "tagged_reply": final_tagged,
            "reply": speech_bundle["reply"],
            "duration_sec": speech_bundle["duration_sec"],
            "audio_base64": speech_bundle["audio_base64"],
            "visemes": speech_bundle["visemes"],
            **(
                {"servo_timeline": speech_bundle["servo_timeline"]}
                if include_timeline
                else {}
            ),
            "latency_sec": {
                "brain": round(t_brain - t0, 2),
                "spoken_kn": round(t_spoken - t_brain, 2),
                "vq_dsp_tts": round(t_tts - t_spoken, 2),
                "total": round(t_tts - t0, 2),
            },
        }

    def process_audio_file(
        self,
        raw_audio_path: str,
        persona_override: Optional[str] = None,
        voice_override: Optional[str] = None,
        mirror_enabled: Optional[bool] = None,
        include_timeline: bool = False,
    ) -> Dict[str, Any]:
        """Runs the full pipeline starting from a raw audio file (WebM/WAV/MP3)."""
        t0 = time.perf_counter()
        transcript = self.stt.transcribe_any_audio(
            raw_audio_path=raw_audio_path,
            work_dir=self.work_dir,
            temp_name=f"in_{uuid.uuid4().hex[:8]}.wav",
        )
        t_stt = time.perf_counter()
        if not transcript:
            return {"error": "Could not recognize speech"}

        result = self.process_text_turn(
            transcript=transcript,
            persona_override=persona_override,
            voice_override=voice_override,
            mirror_enabled=mirror_enabled,
            include_timeline=include_timeline,
        )
        result["latency_sec"]["stt"] = round(t_stt - t0, 2)
        result["latency_sec"]["total"] = round(result["latency_sec"]["total"] + (t_stt - t0), 2)
        return result
