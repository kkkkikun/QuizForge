# QuizForge · 规则与 LLM 协同的题库解析工具

[English](README.md) · 简体中文

把 Word、文字版 PDF 和 TXT 里的题目变成可离线练习的网页。先从原文提取题干、选项和参考答案，再按需让大模型补答或识别遗漏的题目。

[![CI](https://github.com/kkkkikun/QuizForge/actions/workflows/ci.yml/badge.svg)](https://github.com/kkkkikun/QuizForge/actions/workflows/ci.yml)
[![Deploy](https://github.com/kkkkikun/QuizForge/actions/workflows/deploy.yml/badge.svg)](https://github.com/kkkkikun/QuizForge/actions/workflows/deploy.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[英文交互演示](https://kkkkikun.github.io/QuizForge/?demo) · [在线刷题](https://kkkkikun.github.io/QuizForge/) · [离线演示](#离线演示) · [实验记录](docs/evaluation.md) · [命令行用法](#命令行用法)

## 哪些题值得调用模型？

一份资料把答案集中写在最后一页，另一份只有题目。前者可以按题号回填，后者才需要推理。QuizForge 把这两种情况分开处理，让调用预算优先用于已经识别出的存疑题。

**4 份 Word 样本，246 道题，167 道能直接从文档获得答案，79 道待核对。** 这是纯规则解析的结果，组题按子题统计。答案覆盖率为 67.9%，正确率需要单独评测。[查看逐份结果与统计口径](docs/evaluation.md)

```mermaid
flowchart LR
    A[Word / PDF / TXT] --> B[统一文档块 Block]
    B --> C[分节、抽题、回填答案]
    C -->|已有可靠标记| D[Quiz JSON]
    C -->|存疑题优先、剩余文本其次| E[可选 LLM]
    E --> D
    D --> F[存疑题审校与发布校验]
    F -->|通过或警告| G[单文件 HTML / React PWA]
    F -->|错误| H[拦截并定位问题]
```

- **定向补答**　[解析器](quizforge/parse.py)先处理内联答案、Word 高亮和文末答案区，再把存疑题交给模型。遇到特殊排版，可用 `--llm-parse` 按节抽取。
- **调用控制**　[模型客户端](quizforge/llm.py)支持 OpenAI 兼容接口和 Anthropic。两条模型路径共用调用计数逻辑，`--max-llm` 限制调用次数，`--no-llm` 强制本地处理。
- **发布前检查**　[校验器](quizforge/validate.py)拦截答案越界、重复题和空组等错误。缺答案会警告，选项合法但知识上错误的答案仍可能通过。

## 离线演示

需要 Python 3.10+ 和 [uv](https://docs.astral.sh/uv/)。在仓库根目录执行，已有的 API 密钥不会触发模型请求。

```bash
git clone https://github.com/kkkkikun/QuizForge.git
cd QuizForge
uv sync --frozen
uv run --frozen python -m scripts.showcase
```

脚本先统计仓库中的 Word 样本，再用[四道示例题](examples/demo.txt)演示不同预算和异常输出。只有第 1 题附带参考答案。**模型响应由本地代码模拟**，提示词构造、调用计数、JSON 解析和发布校验均走项目代码。

| 场景 | 模拟调用 | 第 1 至 4 题的答案 | 发布校验 |
| --- | ---: | --- | --- |
| 纯规则 | 0 | A · — · — · — | 警告 |
| 预算为 2 | 2 | A · B · C · — | 警告 |
| 第 4 题返回越界选项 | 3 | A · B · C · Z | 拦截 |
| 第 4 题返回合法错项 | 3 | A · B · C · A | 通过 |
| 正常补答 | 3 | A · B · C · D | 通过 |

打开生成的 **`dist/demo.html`** 即可答题。第 4 题问一个字节通常包含多少位，A 是 2，D 是 8。对照最后两行，可以看到为什么还需要核对答案内容。

## 练习与在线转换

在[题库首页](https://kkkkikun.github.io/QuizForge/)选择科目，练习、模拟考试或重做错题。进度保存在当前设备。点击「在线转成题库」可在浏览器中用 Pyodide 本地解析文件，无需上传，浏览器版只使用规则。

<p align="center">
  <img src="docs/screenshot-mobile.png" width="245" alt="手机答题页面" />
  <img src="docs/screenshot-dashboard.png" width="440" alt="进度、正确率与错题导航" />
</p>

[题库首页截图](docs/screenshot-home.png) · [转换页截图](docs/screenshot-convert.png) · [申请新增题库](https://github.com/kkkkikun/QuizForge/issues/new?template=new-quiz.yml)

## 命令行用法

只使用 CLI 可通过 [PyPI](https://pypi.org/project/quizforge-cli/) 安装 `pip install quizforge-cli`。以下示例使用源码仓库。

```bash
# 本地转换并导出 JSON
uv run quizforge data/数据库原理题库.docx --no-llm --json -o db.html

# 查看分节、候选题和滤噪结果，逐题审校存疑项
uv run quizforge examples/demo.txt --no-llm --diagnose --review -o review.html

# 配置好模型后再执行，会向服务商发送题目文本
uv run quizforge examples/demo.txt --max-llm 3 --json -o live.html
```

参照 [.env.example](.env.example) 设置服务商、密钥、接口地址和模型名。OpenAI 兼容模式默认指向 DeepSeek，使用其他服务时请同时修改地址和模型。CLI 检测到可用密钥时会自动启用模型，处理敏感材料时请指定 `--no-llm`。

| 选项 | 用途 |
| --- | --- |
| `-o` / `--json` | 指定 HTML 路径 / 额外保存同名 JSON。已有 JSON 可直接作为输入重新渲染 |
| `--no-llm` / `--max-llm N` | 禁用模型 / 限制应用层调用次数，默认无上限 |
| `--llm-parse` | 启用模型时按节发送文本并抽取题目，结果默认标为存疑 |
| `--review` | 审校顶层存疑题，支持确认、修改答案、跳过和删除 |
| `--diagnose` | 输出文档结构诊断 |
| `--react-frontend frontend` | 读取题库清单并生成前端数据目录 |

## 开发与验证

```bash
uv run pytest -q
uv run python scripts/build_browser_bundle.py --check
cd frontend
npm ci
npm run dev
```

前端使用 React 19、TypeScript、Vite 和 Tailwind CSS。可在 `frontend/` 运行 `npm test` 和 `npm run build`。新增题库时，在仓库根目录运行以下命令，再检查 `data/`、`frontend/quizzes.yaml` 与 `frontend/src/data/` 的改动。

```bash
uv run python scripts/add_quiz.py 复习资料.docx --id network --title 计算机网络期末
```

## 已知限制

- 扫描 PDF 需要先做 OCR。浏览器端 PDF 转为纯文本，表格和版式可能丢失。
- Word 支持内嵌 PNG、JPEG、GIF 和 WebP，暂不支持 WMF 公式图。
- 规则题经模型补答后可能自动解除存疑标记，`--review` 不会覆盖所有模型答案。正式使用前请对照参考答案抽查。

欢迎提交 Issue 或 PR。较大改动可参考 [OpenSpec](openspec/) 和 [变更记录](CHANGELOG.md)。项目采用 [MIT 许可](LICENSE)。
