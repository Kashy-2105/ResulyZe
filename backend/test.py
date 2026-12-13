import unittest

from backend.main import detect_domain, extract_skills, get_label, model


class ResumeMatcherTests(unittest.TestCase):
    def test_local_model_loads(self):
        self.assertIsNotNone(model)

    def test_domain_detection_normalizes_keywords(self):
        self.assertEqual(
            detect_domain("Experience with Natural Language Processing"),
            "AI",
        )

    def test_skill_extraction_uses_word_boundaries(self):
        skills = extract_skills("Science and JavaScript")

        self.assertIn("javascript", skills)
        self.assertNotIn("c", skills)

    def test_match_labels(self):
        self.assertEqual(get_label(0.65), "GOOD")
        self.assertEqual(get_label(0.45), "PARTIAL")
        self.assertEqual(get_label(0.44), "POOR")


if __name__ == "__main__":
    unittest.main()