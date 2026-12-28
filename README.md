# textkit

命令行文本工具箱，Python 3.13 纯标准库实现。本项目用于演练「双会话并行」的 GitHub Flow 协作流程。

## 目标功能（v0.1.0）

| 子命令 | 说明 | 状态 |
| --- | --- | --- |
| `textkit stats TEXT` | 统计字符数、词数、句数与阅读时长，输出 JSON | 待实现（#1） |
| `textkit convert TEXT --to TARGET` | 命名风格转换（snake / camel / pascal / kebab / constant） | 待实现（#2） |

## 功能说明

<!-- 占位行：完成对应 Issue 后，把下面这一行替换为你的功能说明（保留本注释） -->
（待补充）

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