# textkit 使用文档

textkit 是 Python 3.13 纯标准库实现的命令行文本工具箱，提供 `stats`（文本统计）与 `convert`（命名风格转换）两个子命令。本文档面向使用者，说明各子命令的参数、输出与示例；文中示例输出均来自本地实际运行结果。

在仓库根目录通过模块方式运行：

```powershell
python -m textkit <子命令> [参数]
```

若已安装（如 `python -m pip install -e .`），也可以直接使用 `textkit` 命令，参数完全相同。

## 文本统计：`textkit stats TEXT`

### 用法

```powershell
python -m textkit stats "TEXT"
```

- `TEXT`：必填位置参数，待统计的文本。含有空格或标点时请整体用引号括起来；空串写作 `""`，纯空白可写作 `"   "`。

`stats` 向标准输出打印一行 JSON 对象（`ensure_ascii=False`，中文不转义），固定包含以下 5 个整数字段：

| 字段 | 含义 | 计算规则 |
| --- | --- | --- |
| `chars` | 字符数（不计空白） | 统计 `str.isspace()` 为假的字符；字母、数字、汉字、标点均计入 |
| `chars_with_spaces` | 字符数（含空白） | 文本的全部字符数，即 `len(text)` |
| `words` | 词数 | 连续的 ASCII 字母或数字算 1 个词；每个 CJK 基本区汉字（U+4E00–U+9FFF）算 1 个词；标点、空白、符号不计 |
| `sentences` | 句数 | 句末标点为 `。！？!?` 与英文句点 `.`；连续句末标点只算一句；空白文本为 0；仅由句末标点组成的文本算 1 句；末尾没有句末标点的文字也算 1 句 |
| `reading_minutes` | 预估阅读时长（分钟） | 空白文本为 0；否则为 `ceil(chars_with_spaces / 300)`，向上取整 |

### 示例

1. 英文文本：

```powershell
python -m textkit stats "Hello, world!"
```

```json
{"chars": 12, "chars_with_spaces": 13, "words": 2, "sentences": 1, "reading_minutes": 1}
```

2. 中英混排（含连续句末标点）：

```powershell
python -m textkit stats "Python 3 很好用，真的吗？！"
```

```json
{"chars": 16, "chars_with_spaces": 18, "words": 8, "sentences": 1, "reading_minutes": 1}
```

其中 `Python` 与 `3` 各算 1 个英文/数字词，`很好用`、`真的吗` 共 6 个汉字各算 1 个词，合计 8 个词；末尾 `？！` 是连续句末标点，只算 1 句。

3. 纯中文文本：

```powershell
python -m textkit stats "你好，世界！"
```

```json
{"chars": 6, "chars_with_spaces": 6, "words": 4, "sentences": 1, "reading_minutes": 1}
```

4. 空串：

```powershell
python -m textkit stats ""
```

```json
{"chars": 0, "chars_with_spaces": 0, "words": 0, "sentences": 0, "reading_minutes": 0}
```

5. 纯空白：

```powershell
python -m textkit stats "   "
```

```json
{"chars": 0, "chars_with_spaces": 3, "words": 0, "sentences": 0, "reading_minutes": 0}
```

## 命名风格转换：`textkit convert TEXT --to TARGET`

### 用法

```powershell
python -m textkit convert "TEXT" --to TARGET
```

- `TEXT`：必填位置参数，待转换的文本。
- `--to TARGET`：目标命名风格，取值为 `snake`、`camel`、`pascal`、`kebab`、`constant` 之一，默认为 `snake`；传入其它值会被参数解析器拒绝（提示 `invalid choice`，退出码 2）。

`convert` 向标准输出打印转换后的标识符（单个字符串加换行）。

### 目标风格

| `--to` 取值 | 风格 | 规则 | 输入 `"Hello World"` 的结果 |
| --- | --- | --- | --- |
| `snake`（默认） | `snake_case` | 词之间用下划线 `_` 连接，全部小写 | `hello_world` |
| `camel` | `camelCase` | 首词小写，其余词首字母大写，词之间直接相连 | `helloWorld` |
| `pascal` | `PascalCase` | 每个词首字母大写，词之间直接相连 | `HelloWorld` |
| `kebab` | `kebab-case` | 词之间用连字符 `-` 连接，全部小写 | `hello-world` |
| `constant` | `CONSTANT_CASE` | 词之间用下划线 `_` 连接，全部大写 | `HELLO_WORLD` |

五种目标风格示例：

```powershell
python -m textkit convert "Hello World" --to snake
# hello_world

python -m textkit convert "Hello World" --to camel
# helloWorld

python -m textkit convert "Hello World" --to pascal
# HelloWorld

python -m textkit convert "Hello World" --to kebab
# hello-world

python -m textkit convert "Hello World" --to constant
# HELLO_WORLD
```

省略 `--to` 时默认使用 `snake`：

```powershell
python -m textkit convert "helloWorld"
# hello_world
```

### 切词规则（`split_words`）

所有转换都先用 `textkit.convert.split_words(text)` 把输入拆成小写单词列表，再按目标风格重新拼接。切词只处理 ASCII 字母数字（`A-Z`、`a-z`、`0-9`），规则如下：

1. 分隔符：下划线、连字符、空白（空格、制表符、换行等）以及一切非 ASCII 字母数字字符（中文、标点、符号等）都视为分隔符并丢弃。
2. 小写字母或数字之后紧跟大写字母处切分（如 `helloWorld`、`hello2World`）。
3. 连续大写后紧接小写字母时，在最后一个大写字母前切分，使连续大写缩写整体成词（如 `HTTPServer`、`XMLParser`、`getHTTPResponseCode`）。
4. 连续的字母和数字算作一个词，不在字母与数字之间切分（如 `version2`、`v2_api`）。

常见切词示例（默认 `--to snake`）：

| 输入 | `split_words` 结果 | `convert` 输出 |
| --- | --- | --- |
| `helloWorld`（camelCase） | `["hello", "world"]` | `hello_world` |
| `HTTPServer`（连续大写缩写） | `["http", "server"]` | `http_server` |
| `XMLParser` | `["xml", "parser"]` | `xml_parser` |
| `getHTTPResponseCode` | `["get", "http", "response", "code"]` | `get_http_response_code` |
| `version2`（数字粘连） | `["version2"]` | `version2` |
| `v2_api` | `["v2", "api"]` | `v2_api` |
| `hello2World`（数字后接大写） | `["hello2", "world"]` | `hello2_world` |
| `HTTPServer_v2-final name`（混合分隔符） | `["http", "server", "v2", "final", "name"]` | `http_server_v2_final_name` |
| `中文Hello世界`（非 ASCII 按分隔符丢弃） | `["hello"]` | `hello` |
| `""` 或 `"___"`（空串/纯分隔符） | `[]` | 空行 |

更多转换示例：

```powershell
python -m textkit convert "HTTPServer" --to constant
# HTTP_SERVER

python -m textkit convert "v2_api" --to pascal
# V2Api

python -m textkit convert "HTTPServer_v2-final name" --to kebab
# http-server-v2-final-name

python -m textkit convert "中文Hello世界"
# hello
```

空串或纯分隔符输入时，`convert` 输出空行（`to_*` 系列函数返回 `""`）。