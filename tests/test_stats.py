"""textkit.stats 的单元测试。"""

import unittest

from textkit.stats import (
    char_count,
    reading_time_minutes,
    sentence_count,
    text_summary,
    word_count,
)


class CharCountTests(unittest.TestCase):
    def test_empty_text(self):
        self.assertEqual(char_count(""), 0)
        self.assertEqual(char_count("", include_spaces=True), 0)

    def test_excludes_whitespace_by_default(self):
        self.assertEqual(char_count(" a\tb\nc "), 3)

    def test_includes_whitespace_when_asked(self):
        self.assertEqual(char_count(" a\tb\nc ", include_spaces=True), 7)


class WordCountTests(unittest.TestCase):
    def test_empty_or_punctuation_only(self):
        self.assertEqual(word_count(""), 0)
        self.assertEqual(word_count("，。！？ …"), 0)

    def test_english_and_digits(self):
        self.assertEqual(word_count("Hello, world!"), 2)
        self.assertEqual(word_count("v2 and don't"), 4)

    def test_chinese_counts_each_character(self):
        self.assertEqual(word_count("你好，世界！"), 4)

    def test_mixed_english_and_chinese(self):
        self.assertEqual(word_count("Python 3 真好用"), 5)


class SentenceCountTests(unittest.TestCase):
    def test_empty_or_whitespace(self):
        self.assertEqual(sentence_count(""), 0)
        self.assertEqual(sentence_count(" \t\n "), 0)

    def test_text_without_terminator_counts_as_one(self):
        self.assertEqual(sentence_count("你好"), 1)

    def test_multiple_sentences(self):
        self.assertEqual(sentence_count("Hello. 你好！真的吗？！"), 3)

    def test_consecutive_terminators_count_once(self):
        self.assertEqual(sentence_count("真的吗？！"), 1)

    def test_only_terminators_counts_as_one(self):
        self.assertEqual(sentence_count("！？"), 1)

    def test_trailing_sentence_without_period(self):
        self.assertEqual(sentence_count("第一句。第二句"), 2)

    def test_english_periods(self):
        self.assertEqual(sentence_count("One. Two."), 2)


class ReadingTimeTests(unittest.TestCase):
    def test_blank_text_is_zero(self):
        self.assertEqual(reading_time_minutes(""), 0)
        self.assertEqual(reading_time_minutes("   "), 0)

    def test_rounds_up_to_whole_minutes(self):
        self.assertEqual(reading_time_minutes("Hello, world!"), 1)
        self.assertEqual(reading_time_minutes("a" * 300), 1)
        self.assertEqual(reading_time_minutes("a" * 301), 2)

    def test_custom_chars_per_minute(self):
        self.assertEqual(reading_time_minutes("a" * 120, chars_per_minute=60), 2)

    def test_non_positive_chars_per_minute_raises(self):
        for value in (0, -1):
            with self.subTest(chars_per_minute=value), self.assertRaises(ValueError):
                reading_time_minutes("abc", chars_per_minute=value)


class TextSummaryTests(unittest.TestCase):
    def test_empty_text(self):
        self.assertEqual(
            text_summary(""),
            {
                "chars": 0,
                "chars_with_spaces": 0,
                "words": 0,
                "sentences": 0,
                "reading_minutes": 0,
            },
        )

    def test_hello_world(self):
        self.assertEqual(
            text_summary("Hello, world!"),
            {
                "chars": 12,
                "chars_with_spaces": 13,
                "words": 2,
                "sentences": 1,
                "reading_minutes": 1,
            },
        )

    def test_chinese_text(self):
        self.assertEqual(
            text_summary("你好，世界！今天天气不错。"),
            {
                "chars": 13,
                "chars_with_spaces": 13,
                "words": 10,
                "sentences": 2,
                "reading_minutes": 1,
            },
        )

    def test_whitespace_only(self):
        summary = text_summary("   ")
        self.assertEqual(summary["chars"], 0)
        self.assertEqual(summary["chars_with_spaces"], 3)
        self.assertEqual(summary["reading_minutes"], 0)


if __name__ == "__main__":
    unittest.main()
