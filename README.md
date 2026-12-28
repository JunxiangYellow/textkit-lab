# textkit

命令行文本工具箱，Python 3.13 纯标准库实现。本项目用于演练「双会话并行」的 GitHub Flow 协作流程。

## 目标功能（v0.1.0）

| 子命令 | 说明 | 状态 |
| --- | --- | --- |
| `textkit stats TEXT` | 统计字符数、词数、句数与阅读时长，输出 JSON | 已实现（#1） |
| `textkit convert TEXT --to TARGET` | 命名风格转换（snake / camel / pascal / kebab / constant） | 已实现（#2） |

## 功能说明

<!-- 占位行：完成对应 Issue 后，把下面这一行替换为你的功能说明（保留本注释） -->
- `stats`：统计文本的字符数（默认不计空白，可选计入）、词数（英文/数字按连续串、每个 CJK 汉字各计一个词）、句数与预估阅读时长（默认 300 字符/分钟，向上取整）。
- `textkit convert TEXT --to TARGET`：命名风格转换。`split_words` 按分隔符与大小写边界（含连续大写缩写、数字）把任意风格文本拆成小写单词；`to_snake`、`to_camel`、`to_pascal`、`to_kebab`、`to_constant` 分别输出 `snake_case`、`camelCase`、`PascalCase`、`kebab-case`、`CONSTANT_CASE`，`convert_all` 一次返回五种风格；空串或纯分隔符返回空串。

## 快速开始

```powershell
python -m textkit stats "Hello, world!"
# {"chars": 12, "chars_with_spaces": 13, "words": 2, "sentences": 1, "reading_minutes": 1}

python -m textkit convert "hello world" --to camel
# helloWorld
```

## 开发与测试

```powershell
# 安装开发依赖（ruff、coverage）
python -m pip install -r requirements-dev.txt

# 运行测试
python -m unittest discover -s tests -v

# 代码风格与格式
ruff check .
ruff format --check .

# 覆盖率（门槛 95%）
coverage run -m unittest discover -s tests
coverage report -m --fail-under=95
```

## 协作流程

分支、提交、PR、评审与同步约定见 [CONTRIBUTING.md](CONTRIBUTING.md)。