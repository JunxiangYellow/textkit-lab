"""textkit CLI 端到端测试。

通过 ``subprocess`` 运行真实的 ``python -m textkit``，断言实际输出，不使用 mock。
"""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    """以仓库根目录为工作目录运行 ``python -m textkit``。

    Args:
        *args: 传给 textkit 的命令行参数。

    Returns:
        ``subprocess.CompletedProcess``，stdout/stderr 以 UTF-8 解码。
    """
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, "-m", "textkit", *args],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


class StatsCommandTests(unittest.TestCase):
    def test_stats_hello_world(self):
        result = run_cli("stats", "Hello, world!")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {
                "chars": 12,
                "chars_with_spaces": 13,
                "words": 2,
                "sentences": 1,
                "reading_minutes": 1,
            },
        )

    def test_stats_chinese_text(self):
        result = run_cli("stats", "你好，世界！")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {
                "chars": 6,
                "chars_with_spaces": 6,
                "words": 4,
                "sentences": 1,
                "reading_minutes": 1,
            },
        )

    def test_stats_empty_text(self):
        result = run_cli("stats", "")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {
                "chars": 0,
                "chars_with_spaces": 0,
                "words": 0,
                "sentences": 0,
                "reading_minutes": 0,
            },
        )


class ConvertCommandTests(unittest.TestCase):
    def test_all_targets(self):
        expected = {
            "snake": "hello_world",
            "camel": "helloWorld",
            "pascal": "HelloWorld",
            "kebab": "hello-world",
            "constant": "HELLO_WORLD",
        }
        for target, value in expected.items():
            with self.subTest(target=target):
                result = run_cli("convert", "Hello World", "--to", target)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), value)

    def test_default_target_is_snake(self):
        result = run_cli("convert", "Hello World")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "hello_world")

    def test_invalid_target_exits_with_two(self):
        result = run_cli("convert", "x", "--to", "bogus")
        self.assertEqual(result.returncode, 2)
        self.assertTrue(result.stderr.strip())


if __name__ == "__main__":
    unittest.main()
