"""脚手架冒烟测试：验证包可导入、CLI 参数解析与子命令分发。

两个子命令的真实实现由 Issue #1 / #2 分别补齐；这里用假模块验证分发逻辑，
因此无论真实模块是否已合并，本文件都保持有效。
"""

import io
import json
import subprocess
import sys
import types
import unittest
from contextlib import redirect_stdout
from unittest import mock

import textkit
from textkit.cli import build_parser, main


class PackageTests(unittest.TestCase):
    def test_version_is_non_empty_string(self):
        self.assertIsInstance(textkit.__version__, str)
        self.assertTrue(textkit.__version__.strip())


class ParserTests(unittest.TestCase):
    def test_stats_defaults(self):
        args = build_parser().parse_args(["stats", "hello"])
        self.assertEqual(args.command, "stats")
        self.assertEqual(args.text, "hello")

    def test_convert_defaults(self):
        args = build_parser().parse_args(["convert", "hello world"])
        self.assertEqual(args.command, "convert")
        self.assertEqual(args.target, "snake")
        self.assertEqual(args.text, "hello world")

    def test_convert_target(self):
        args = build_parser().parse_args(["convert", "hello world", "--to", "camel"])
        self.assertEqual(args.target, "camel")

    def test_missing_command_exits(self):
        with self.assertRaises(SystemExit) as ctx, mock.patch("sys.stderr", io.StringIO()):
            build_parser().parse_args([])
        self.assertEqual(ctx.exception.code, 2)

    def test_help_exits_zero(self):
        out = io.StringIO()
        with self.assertRaises(SystemExit) as ctx, redirect_stdout(out):
            build_parser().parse_args(["--help"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn("stats", out.getvalue())


class DispatchTests(unittest.TestCase):
    def test_stats_dispatch(self):
        fake_stats = types.ModuleType("textkit.stats")
        fake_stats.text_summary = lambda text: {"chars": len(text)}
        out = io.StringIO()
        with mock.patch.dict(sys.modules, {"textkit.stats": fake_stats}), redirect_stdout(out):
            code = main(["stats", "abc"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue()), {"chars": 3})

    def test_convert_dispatch(self):
        fake_convert = types.ModuleType("textkit.convert")
        fake_convert.to_kebab = lambda text: text.replace(" ", "-")
        out = io.StringIO()
        with mock.patch.dict(sys.modules, {"textkit.convert": fake_convert}), redirect_stdout(out):
            code = main(["convert", "hello world", "--to", "kebab"])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue().strip(), "hello-world")


class ModuleEntryTests(unittest.TestCase):
    def test_python_m_textkit_help(self):
        result = subprocess.run(
            [sys.executable, "-m", "textkit", "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("stats", result.stdout)


if __name__ == "__main__":
    unittest.main()
