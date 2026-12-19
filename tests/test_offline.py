"""Offline unit tests for StyleMirrorEngine, SpokenKannada rules, and Viseme timeline."""

import unittest

from sarathi.spoken_kannada import apply_spoken_kannada_rules, strip_voice_tags
from sarathi.style_mirror import StyleMirrorEngine
from sarathi.visemes import build_kannada_viseme_sequence, generate_smoothed_servo_timeline


class TestSarathiOfflineModules(unittest.TestCase):
    def test_style_mirroring(self):
        sm = StyleMirrorEngine()
        self.assertEqual(sm.update("ಹಾಯ್ ಮಚ್ಚಾ, ಏನ್ ನಡೀತಿದೆ?")["address"], "ಮಚ್ಚಾ")
        self.assertEqual(sm.update("What bro, chill?")["address"], "ಬ್ರೋ")
        self.assertEqual(sm.update("ನಮಸ್ಕಾರ, ನೀವು ಹೇಗಿದ್ದೀರಾ?")["register"], "friendly_respectful")
        self.assertEqual(sm.reset()["label"], "Friendly Mode")

    def test_spoken_kannada_rules_preserve_tags(self):
        out = apply_spoken_kannada_rules(
            "<MiddleVoice> ಒಳ್ಳೆಯ ಸ್ನೇಹಿತರು ಕೇಳುವುದಿಲ್ಲ ಬಿಡಿ!",
            register="buddy_slang",
        )
        self.assertIn("<MiddleVoice>", out)
        self.assertIn("ಒಳ್ಳೆ", out)
        self.assertIn("ಫ್ರೆಂಡ್ಸ್", out)
        self.assertIn("ಕೇಳಲ್ಲ", out)
        self.assertTrue(out.endswith("ಬಿಡು!"))
        self.assertEqual(strip_voice_tags(out), "ಒಳ್ಳೆ ಫ್ರೆಂಡ್ಸ್ ಕೇಳಲ್ಲ ಬಿಡು!")

    def test_general_verb_contractions(self):
        out = apply_spoken_kannada_rules("ಓದುವುದಕ್ಕೆ ಮತ್ತು ಬರೆಯುವುದು", register="friendly_casual")
        self.assertEqual(out, "ಓದೋಕೆ ಮತ್ತು ಬರೆಯೋದು")

    def test_kannada_viseme_timeline(self):
        seq = build_kannada_viseme_sequence("ಆಮೇಲೆ ಬಾ")
        self.assertEqual(seq[0]["angle"], 135)  # 'ಆ' wide open
        self.assertEqual(seq[1]["angle"], 0)    # 'ಮ' closed bilabial
        tl = generate_smoothed_servo_timeline("ಆಮೇಲೆ ಬಾ", duration_sec=0.5, step_ms=25)
        self.assertGreater(len(tl), 5)
        self.assertEqual(tl[-1]["angle"], 0)


if __name__ == "__main__":
    unittest.main()
