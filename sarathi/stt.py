"""Sequential Gnani Speech-to-Text wrapper (kn-IN primary, en-IN fallback)."""

from pathlib import Path
import subprocess


def convert_audio_to_16k_wav(input_path: str, output_wav_path: str) -> str:
    """Converts browser WebM/MP3/OGG audio into mono 16 kHz WAV for STT."""
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(input_path), "-ar", "16000", "-ac", "1", str(output_wav_path)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    return str(output_wav_path)


class SarathiSTT:
    """Runs kn-IN first and falls back to en-IN only if empty (prevents HTTP 429 limits)."""

    def __init__(self, api_key: str):
        from gnani.stt import GnaniSTTClient

        self.client = GnaniSTTClient(api_key=api_key)

    def transcribe(self, wav_path: str) -> str:
        # 1. Primary: Kannada (kn-IN)
        try:
            res = self.client.transcribe(str(wav_path), language_code="kn-IN")
            kn = res.get("transcript", "").strip()
            if kn:
                return kn
        except Exception as err:
            print(f"[STT kn-IN error]: {err}")

        # 2. Fallback: Indian English (en-IN)
        try:
            res = self.client.transcribe(str(wav_path), language_code="en-IN")
            return res.get("transcript", "").strip()
        except Exception as err:
            print(f"[STT en-IN error]: {err}")
            return ""

    def transcribe_any_audio(self, raw_audio_path: str, work_dir: Path, temp_name: str) -> str:
        wav_path = work_dir / temp_name
        try:
            convert_audio_to_16k_wav(raw_audio_path, str(wav_path))
            return self.transcribe(str(wav_path))
        finally:
            wav_path.unlink(missing_ok=True)
