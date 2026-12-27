import unittest

from app.email_analyzer import analyze_email


class AnalyzerTests(unittest.TestCase):

    def test_interview(self):
        result = analyze_email(
            "You are invited for an interview tomorrow. "
            "Please respond by tomorrow."
        )

        self.assertEqual(
            result.category,
            "Interview Invitations",
        )

        self.assertEqual(
            result.priority,
            "High",
        )

    def test_empty(self):
        with self.assertRaises(ValueError):
            analyze_email("  ")


if __name__ == "__main__":
    unittest.main()