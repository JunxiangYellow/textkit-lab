"""命名风格转换模块。

提供将任意风格文本拆分为小写单词列表的 :func:`split_words`，以及在
``snake_case``、``camelCase``、``PascalCase``、``kebab-case`` 与
``CONSTANT_CASE`` 之间互相转换的公开函数（只处理 ASCII 字母数字）。
"""

from __future__ import annotations

import re

_ALNUM_RUN = re.compile(r"[A-Za-z0-9]+")


def _is_ascii_lower(char: str) -> bool:
    """判断字符是否为 ASCII 小写字母。"""
    return "a" <= char <= "z"


def _is_ascii_upper(char: str) -> bool:
    """判断字符是否为 ASCII 大写字母。"""
    return "A" <= char <= "Z"


def _is_ascii_digit(char: str) -> bool:
    """判断字符是否为 ASCII 数字。"""
    return "0" <= char <= "9"


def _capitalize(word: str) -> str:
    """把已是小写的单词首字母转为大写。"""
    return word[:1].upper() + word[1:]


def split_words(text: str) -> list[str]:
    """将任意风格文本拆成小写单词列表（只处理 ASCII 字母数字）。

    下划线、连字符、空白以及一切非 ASCII 字母数字字符都视为分隔符并丢弃；
    连续字母数字初始算作一个词，再按大小写边界切分：

    - 小写字母或数字后紧跟大写字母处切分（如 ``hello2World``、``v2Api``）；
    - 连续大写后紧接小写字母时，在最后一个大写字母前切分
      （如 ``HTTPServer``、``XMLParser``、``getHTTPResponseCode``）。

    Args:
        text: 待拆分的文本，可以是任意命名风格或混合分隔符的文本。

    Returns:
        小写单词列表；空串或纯分隔符输入返回 ``[]``。
    """
    words: list[str] = []
    for match in _ALNUM_RUN.finditer(text):
        run = match.group(0)
        start = 0
        for index in range(1, len(run)):
            previous = run[index - 1]
            current = run[index]
            if not _is_ascii_upper(current):
                continue
            after_word = _is_ascii_lower(previous) or _is_ascii_digit(previous)
            after_acronym = (
                _is_ascii_upper(previous)
                and index + 1 < len(run)
                and _is_ascii_lower(run[index + 1])
            )
            if after_word or after_acronym:
                words.append(run[start:index].lower())
                start = index
        words.append(run[start:].lower())
    return words


def to_snake(text: str) -> str:
    """转换为 ``snake_case``：词之间用下划线连接，全部小写。

    Args:
        text: 待转换的文本。

    Returns:
        转换结果；空串或纯分隔符输入返回 ``""``。
    """
    return "_".join(split_words(text))


def to_camel(text: str) -> str:
    """转换为 ``camelCase``：首词小写，其余词首字母大写并直接相连。

    Args:
        text: 待转换的文本。

    Returns:
        转换结果；空串或纯分隔符输入返回 ``""``。
    """
    words = split_words(text)
    if not words:
        return ""
    return words[0] + "".join(_capitalize(word) for word in words[1:])


def to_pascal(text: str) -> str:
    """转换为 ``PascalCase``：每个词首字母大写并直接相连。

    Args:
        text: 待转换的文本。

    Returns:
        转换结果；空串或纯分隔符输入返回 ``""``。
    """
    return "".join(_capitalize(word) for word in split_words(text))


def to_kebab(text: str) -> str:
    """转换为 ``kebab-case``：词之间用连字符连接，全部小写。

    Args:
        text: 待转换的文本。

    Returns:
        转换结果；空串或纯分隔符输入返回 ``""``。
    """
    return "-".join(split_words(text))


def to_constant(text: str) -> str:
    """转换为 ``CONSTANT_CASE``：词之间用下划线连接，全部大写。

    Args:
        text: 待转换的文本。

    Returns:
        转换结果；空串或纯分隔符输入返回 ``""``。
    """
    return "_".join(word.upper() for word in split_words(text))


def convert_all(text: str) -> dict[str, str]:
    """一次返回文本在五种命名风格下的转换结果。

    Args:
        text: 待转换的文本。

    Returns:
        键依次为 ``snake``、``camel``、``pascal``、``kebab``、``constant``
        的字典，值为对应风格的转换结果。
    """
    return {
        "snake": to_snake(text),
        "camel": to_camel(text),
        "pascal": to_pascal(text),
        "kebab": to_kebab(text),
        "constant": to_constant(text),
    }
