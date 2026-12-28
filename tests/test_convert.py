"""textkit.convert 命名风格转换模块的单元测试。"""

import io
import unittest
from contextlib import redirect_stdout

from textkit.cli import main
from textkit.convert import (
    convert_all,
    split_words,
    to_camel,
    to_constant,
    to_kebab,
    to_pascal,
    to_snake,
)


class SplitWordsTests(unittest.TestCase):
    def test_single_lower_word(self):
        self.assertEqual(split_words("hello"), ["hello"])

    def test_separators(self):
        self.assertEqual(split_words("hello_world"), ["hello", "world"])
        self.assertEqual(split_words("hello-world"), ["hello", "world"])
        self.assertEqual(split_words("hello world"), ["hello", "world"])
        self.assertEqual(split_words("  hello\t\nworld  "), ["hello", "world"])

    def test_mixed_separators(self):
        self.assertEqual(
            split_words("hello_world-test  foo__bar--baz"),
            ["hello", "world", "test", "foo", "bar", "baz"],
        )

    def test_lower_to_upper_boundary(self):
        self.assertEqual(split_words("helloWorld"), ["hello", "world"])
        self.assertEqual(split_words("helloWorldFooBar"), ["hello", "world", "foo", "bar"])

    def test_acronym_boundary(self):
        self.assertEqual(split_words("HTTPServer"), ["http", "server"])
        self.assertEqual(split_words("XMLParser"), ["xml", "parser"])
        self.assertEqual(split_words("getHTTPResponseCode"), ["get", "http", "response", "code"])

    def test_all_upper_word(self):
        self.assertEqual(split_words("HTTP"), ["http"])
        self.assertEqual(split_words("API"), ["api"])

    def test_single_letters(self):
        self.assertEqual(split_words("aB"), ["a", "b"])
        self.assertEqual(split_words("ABc"), ["a", "bc"])
        self.assertEqual(split_words("A"), ["a"])

    def test_digits_stay_with_word(self):
        self.assertEqual(split_words("version2"), ["version2"])
        self.assertEqual(split_words("v2_api"), ["v2", "api"])
        self.assertEqual(split_words("hello2World"), ["hello2", "world"])
        self.assertEqual(split_words("HTTP2Server"), ["http2", "server"])
        self.assertEqual(split_words("abc123def"), ["abc123def"])

    def test_non_ascii_is_separator(self):
        self.assertEqual(split_words("中文"), [])
        self.assertEqual(split_words("hello中文World"), ["hello", "world"])
        self.assertEqual(split_words("café"), ["caf"])
        self.assertEqual(split_words("hello,world!"), ["hello", "world"])

    def test_empty_or_only_separators(self):
        self.assertEqual(split_words(""), [])
        self.assertEqual(split_words("   "), [])
        self.assertEqual(split_words("_- .:;/"), [])
        self.assertEqual(split_words("___---___"), [])

    def test_mixed_case_and_separators(self):
        self.assertEqual(
            split_words("HTTPServer_v2-final name"), ["http", "server", "v2", "final", "name"]
        )

    def test_all_words_are_lowercase(self):
        self.assertEqual(split_words("MyHTTPServer2Name"), ["my", "http", "server2", "name"])


class ToSnakeTests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(to_snake("HTTPServer"), "http_server")
        self.assertEqual(to_snake("hello world"), "hello_world")
        self.assertEqual(to_snake("helloWorld"), "hello_world")
        self.assertEqual(to_snake("Hello-World"), "hello_world")
        self.assertEqual(to_snake("  HTTP   Server  "), "http_server")

    def test_already_snake(self):
        self.assertEqual(to_snake("hello_world"), "hello_world")
        self.assertEqual(to_snake("v2_api"), "v2_api")

    def test_empty(self):
        self.assertEqual(to_snake(""), "")
        self.assertEqual(to_snake("---"), "")


class ToCamelTests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(to_camel("hello world"), "helloWorld")
        self.assertEqual(to_camel("Hello World"), "helloWorld")
        self.assertEqual(to_camel("hello_world"), "helloWorld")
        self.assertEqual(to_camel("HTTPServer"), "httpServer")

    def test_already_camel(self):
        self.assertEqual(to_camel("helloWorld"), "helloWorld")
        self.assertEqual(to_camel("getHTTPResponseCode"), "getHttpResponseCode")

    def test_single_word(self):
        self.assertEqual(to_camel("Hello"), "hello")
        self.assertEqual(to_camel("VERSION2"), "version2")

    def test_empty(self):
        self.assertEqual(to_camel(""), "")
        self.assertEqual(to_camel("___"), "")


class ToPascalTests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(to_pascal("hello world"), "HelloWorld")
        self.assertEqual(to_pascal("hello_world"), "HelloWorld")
        self.assertEqual(to_pascal("hello-world"), "HelloWorld")
        self.assertEqual(to_pascal("HTTPServer"), "HttpServer")

    def test_already_pascal(self):
        self.assertEqual(to_pascal("HelloWorld"), "HelloWorld")

    def test_single_word(self):
        self.assertEqual(to_pascal("hello"), "Hello")
        self.assertEqual(to_pascal("version2"), "Version2")

    def test_empty(self):
        self.assertEqual(to_pascal(""), "")
        self.assertEqual(to_pascal(" _- "), "")


class ToKebabTests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(to_kebab("Hello World"), "hello-world")
        self.assertEqual(to_kebab("hello_world"), "hello-world")
        self.assertEqual(to_kebab("helloWorld"), "hello-world")
        self.assertEqual(to_kebab("HTTPServer"), "http-server")

    def test_already_kebab(self):
        self.assertEqual(to_kebab("hello-world"), "hello-world")
        self.assertEqual(to_kebab("v2-api"), "v2-api")

    def test_empty(self):
        self.assertEqual(to_kebab(""), "")
        self.assertEqual(to_kebab(" / "), "")


class ToConstantTests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(to_constant("HTTPServer"), "HTTP_SERVER")
        self.assertEqual(to_constant("hello world"), "HELLO_WORLD")
        self.assertEqual(to_constant("helloWorld"), "HELLO_WORLD")
        self.assertEqual(to_constant("kebab-case"), "KEBAB_CASE")

    def test_already_constant(self):
        self.assertEqual(to_constant("HELLO_WORLD"), "HELLO_WORLD")

    def test_empty(self):
        self.assertEqual(to_constant(""), "")
        self.assertEqual(to_constant("---"), "")


class ConvertAllTests(unittest.TestCase):
    def test_keys_and_values(self):
        result = convert_all("HTTPServer v2")
        self.assertEqual(list(result.keys()), ["snake", "camel", "pascal", "kebab", "constant"])
        self.assertEqual(
            result,
            {
                "snake": "http_server_v2",
                "camel": "httpServerV2",
                "pascal": "HttpServerV2",
                "kebab": "http-server-v2",
                "constant": "HTTP_SERVER_V2",
            },
        )

    def test_empty(self):
        self.assertEqual(
            convert_all(""),
            {"snake": "", "camel": "", "pascal": "", "kebab": "", "constant": ""},
        )


class CliIntegrationTests(unittest.TestCase):
    def test_convert_subcommand_uses_real_module(self):
        for target, expected in (
            ("snake", "http_server"),
            ("camel", "httpServer"),
            ("pascal", "HttpServer"),
            ("kebab", "http-server"),
            ("constant", "HTTP_SERVER"),
        ):
            with self.subTest(target=target):
                out = io.StringIO()
                with redirect_stdout(out):
                    code = main(["convert", "HTTPServer", "--to", target])
                self.assertEqual(code, 0)
                self.assertEqual(out.getvalue().strip(), expected)


if __name__ == "__main__":
    unittest.main()
