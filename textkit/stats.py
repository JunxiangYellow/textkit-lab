"""文本统计：字符数、词数、句数与阅读时长。"""

from __future__ import annotations

import math
import re

_ASCII_WORD_RE = re.compile(r"[A-Za-z0-9]+")
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_SENTENCE_SPLIT_RE = re.compile(r"[。！？!?.]+")


def char_count(text: str, *, include_spaces: bool = False) -> int:
    """统计字符数。

    默认不计空白字符（``str.isspace()`` 为真的字符）；``include_spaces=True``
    时统计全部字符。

    Args:
        text: 待统计的文本。
        include_spaces: 是否把空白字符（``str.isspace()`` 为真的字符）也计入，
            默认为 ``False``。

    Returns:
        字符数。
    """
    if include_spaces:
        return len(text)
    return sum(1 for ch in text if not ch.isspace())


def word_count(text: str) -> int:
    """统计词数。

    英文/数字：连续 ASCII 字母或数字计 1 个词；中文：每个 CJK 基本区汉字
    （U+4E00–U+9FFF）计 1 个词；其他字符不计。

    Args:
        text: 待统计的文本。

    Returns:
        词数。
    """
    return len(_ASCII_WORD_RE.findall(text)) + len(_CJK_RE.findall(text))


def sentence_count(text: str) -> int:
    """统计句数。

    句末标点为 ``。！？!?`` 与英文句点 ``.``；连续句末标点只算一句；
    空白文本返回 0；仅由句末标点组成的文本计 1 句；最后一段没有句末标点的
    文字也算 1 句。

    Args:
        text: 待统计的文本。

    Returns:
        句数。
    """
    stripped = text.strip()
    if not stripped:
        return 0
    parts = _SENTENCE_SPLIT_RE.split(stripped)
    count = sum(1 for part in parts if part.strip())
    return count if count else 1


def reading_time_minutes(text: str, *, chars_per_minute: int = 300) -> int:
    """估算阅读时长（分钟，向上取整）。

    空白文本返回 0；否则为 ``ceil(chars_with_spaces / chars_per_minute)``。

    Args:
        text: 待估算的文本。
        chars_per_minute: 每分钟阅读字符数，默认 300。

    Returns:
        预估阅读时长（分钟，向上取整）。

    Raises:
        ValueError: ``chars_per_minute`` 小于等于 0 时抛出。
    """
    if chars_per_minute <= 0:
        raise ValueError("chars_per_minute 必须为正整数")
    if not text.strip():
        return 0
    return math.ceil(char_count(text, include_spaces=True) / chars_per_minute)


def text_summary(text: str) -> dict[str, int]:
    """返回文本统计摘要。

    Args:
        text: 待统计的文本。

    Returns:
        固定键的字典：``chars``、``chars_with_spaces``、``words``、
        ``sentences``、``reading_minutes``。
    """
    return {
        "chars": char_count(text),
        "chars_with_spaces": char_count(text, include_spaces=True),
        "words": word_count(text),
        "sentences": sentence_count(text),
        "reading_minutes": reading_time_minutes(text),
    }
