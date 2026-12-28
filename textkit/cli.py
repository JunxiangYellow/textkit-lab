"""textkit 命令行入口。

子命令：
- ``textkit stats TEXT``：统计字符数、词数、句数与阅读时长，输出 JSON。
- ``textkit convert TEXT --to TARGET``：命名风格转换。

具体实现分别位于 ``textkit.stats`` 与 ``textkit.convert``，这里延迟导入，
脚手架阶段两个模块尚未实现也不影响 ``--help`` 与参数解析。
"""

from __future__ import annotations

import argparse
import importlib
import json
from collections.abc import Sequence

CONVERT_TARGETS = ("snake", "camel", "pascal", "kebab", "constant")


def build_parser() -> argparse.ArgumentParser:
    """构造命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="textkit",
        description="命令行文本工具箱：统计文本与转换命名风格。",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    stats_parser = subparsers.add_parser("stats", help="统计文本的字符、词数、句数与阅读时长")
    stats_parser.add_argument("text", help="待统计的文本")

    convert_parser = subparsers.add_parser("convert", help="转换命名风格")
    convert_parser.add_argument("text", help="待转换的文本")
    convert_parser.add_argument(
        "--to",
        dest="target",
        choices=CONVERT_TARGETS,
        default="snake",
        help="目标命名风格（默认 snake）",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """命令行主函数，返回进程退出码。"""
    args = build_parser().parse_args(argv)

    if args.command == "stats":
        stats = importlib.import_module("textkit.stats")
        print(json.dumps(stats.text_summary(args.text), ensure_ascii=False))
        return 0

    convert = importlib.import_module("textkit.convert")
    converter = getattr(convert, f"to_{args.target}")
    print(converter(args.text))
    return 0
