import unittest

from app.reply_generator import (
    generate_replies,
    check_quality,
)


class GeneratorTests(unittest.TestCase):

    def test_three_distinct_suggestions(self):
        replies = generate_replies(
            "Meeting Requests",
            "Professional",
        )

        self.assertEqual(len(replies), 3)
        self.assertEqual(len(set(replies)), 3)

    def test_custom_template(self):
        replies = generate_replies(
            "Meeting Requests",
            "Friendly",
            ["Hello, custom response."],
        )

        self.assertEqual(
            replies[0],
            "Hello, custom response.",
        )

    def test_quality_empty(self):
        self.assertIn(
            "empty",
            check_quality("")[0].lower(),
        )


if __name__ == "__main__":
    unittest.main()