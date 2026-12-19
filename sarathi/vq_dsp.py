"""Stage 4: Vocal Intelligence (VQ) Prosody DSP Engine + Gnani timbre-v3.0 TTS."""

from pathlib import Path
import re
import subprocess
from typing import Dict, Optional
import uuid

import numpy as np

from .config import DEFAULT_PAUSE_TAGS_MS, DEFAULT_VQ_DSP_PROFILES


def apply_edge_fade(audio: np.ndarray, sr: int, fade_ms: float = 15.0) -> np.ndarray:
    """Applies a smooth cosine fade-in/out so stitched audio chunks never click."""
    fade_len = int(sr * (fade_ms / 1000.0))
    if fade_len <= 0 or len(audio) < fade_len * 2:
        return audio
    out = audio.copy()
    ramp = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, fade_len, dtype=np.float32)))
    out[:fade_len] *= ramp
    out[-fade_len:] *= ramp[::-1]
    return out


class VQProsodyEngine:
    """Parses custom VQ tags, calls Gnani timbre-v3.0 TTS, applies ffmpeg DSP, and stitches WAV."""

    def __init__(
        self,
        api_key: str,
        voice_name: str = "Shivani",
        tts_model: str = "timbre-v3.0",
        target_sr: int = 24000,
        work_dir: str = "/tmp/sarathi_web_audio",
        vq_profiles: Optional[Dict[str, Dict[str, Optional[object]]]] = None,
        pause_tags_ms: Optional[Dict[str, int]] = None,
    ):
        from gnani.tts import GnaniTTSClient

        self.tts = GnaniTTSClient(api_key=api_key)
        self.voice_name = voice_name
        self.tts_model = tts_model
        self.target_sr = target_sr
        self.work_dir = Path(work_dir)
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self.vq_profiles = vq_profiles or {k: dict(v) for k, v in DEFAULT_VQ_DSP_PROFILES.items()}
        self.pause_tags_ms = pause_tags_ms or dict(DEFAULT_PAUSE_TAGS_MS)
        self._tag_pattern = re.compile(
            r"<(" + "|".join(list(self.vq_profiles.keys()) + list(self.pause_tags_ms.keys())) + r")>"
        )

    def apply_vq_dsp(self, in_wav: str, out_wav: str, profile_name: str, orig_sr: int) -> None:
        cfg = self.vq_profiles.get(profile_name, self.vq_profiles["Default"])
        semitones = float(cfg["semitones"])
        speed = float(cfg["speed"])
        volume = float(cfg["volume"])
        eq = cfg.get("eq")

        filters = []
        if abs(semitones) > 0.01:
            pitch_factor = 2.0 ** (semitones / 12.0)
            new_rate = int(round(orig_sr * pitch_factor))
            tempo_comp = max(0.5, min(2.0, (1.0 / pitch_factor) * speed))
            filters.append(f"asetrate={new_rate}")
            filters.append(f"aresample={self.target_sr}")
            filters.append(f"atempo={tempo_comp:.4f}")
        elif abs(speed - 1.0) > 0.01:
            filters.append(f"atempo={max(0.5, min(2.0, speed)):.4f}")

        if eq:
            filters.append(str(eq))
        if abs(volume - 1.0) > 0.01:
            filters.append(f"volume={volume:.3f}")

        cmd = ["ffmpeg", "-y", "-i", in_wav, "-ar", str(self.target_sr), "-ac", "1"]
        if filters:
            cmd.extend(["-af", ",".join(filters)])
        cmd.append(out_wav)

        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    def synthesize(
        self,
        tagged_text: str,
        output_wav_path: Path,
        voice_override: Optional[str] = None,
    ) -> float:
        """Synthesizes tagged Kannada text to output_wav_path and returns audio duration in seconds."""
        import soundfile as sf

        tokens = self._tag_pattern.split(tagged_text)
        active_profile = "Default"
        audio_chunks = []
        temp_files = []
        voice = voice_override or self.voice_name

        try:
            for i, tok in enumerate(tokens):
                if not tok or not tok.strip():
                    continue

                if i % 2 == 1:
                    if tok in self.pause_tags_ms:
                        pause_samples = int(self.target_sr * (self.pause_tags_ms[tok] / 1000.0))
                        audio_chunks.append(np.zeros(pause_samples, dtype=np.float32))
                    elif tok in self.vq_profiles:
                        active_profile = tok
                    continue

                segment_text = tok.strip()
                if not re.sub(r"<[^>]+>|[\s.,!?]", "", segment_text):
                    continue

                raw_seg = self.work_dir / f"seg_raw_{uuid.uuid4().hex[:6]}.wav"
                dsp_seg = self.work_dir / f"seg_dsp_{uuid.uuid4().hex[:6]}.wav"
                temp_files.extend([raw_seg, dsp_seg])

                self.tts.synthesize(
                    segment_text,
                    voice=voice,
                    model=self.tts_model,
                    language="kn-IN",
                    output_file=str(raw_seg),
                )

                _, orig_sr = sf.read(str(raw_seg), dtype="float32")
                self.apply_vq_dsp(str(raw_seg), str(dsp_seg), active_profile, orig_sr=orig_sr)

                data, _ = sf.read(str(dsp_seg), dtype="float32")
                if data.ndim > 1:
                    data = data.mean(axis=1)
                audio_chunks.append(apply_edge_fade(data, self.target_sr, fade_ms=15.0))

            if not audio_chunks:
                raise RuntimeError("No speakable audio segments were generated.")

            combined = np.concatenate(audio_chunks)
            peak = float(np.max(np.abs(combined)))
            if peak > 0.98:
                combined = combined * (0.98 / peak)

            sf.write(str(output_wav_path), combined, self.target_sr)
            return float(len(combined) / self.target_sr)
        finally:
            for f in temp_files:
                f.unlink(missing_ok=True)
