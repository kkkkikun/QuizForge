# QuizForge

English · [简体中文](README.zh-CN.md)

**Turn study guides into offline quizzes.** QuizForge extracts questions from Word documents, text-based PDFs, and plain text. It uses answer keys when available and can ask an LLM to fill gaps. The result is a single HTML file you can open without a server.

[**Try the interactive demo →**](https://kkkkikun.github.io/QuizForge/?demo) · [Convert a file](https://kkkkikun.github.io/QuizForge/convert?lang=en) · [Run locally](#run-the-offline-demo) · [MIT license](LICENSE)

[![English demo showing a three-call budget, four extracted answers, and a quiz preview](docs/demo-en.png)](https://kkkkikun.github.io/QuizForge/?demo)

In the demo, set the call limit to **2** to leave the last question unanswered. Restore it to **3**, then compare **Invalid · Z** with **Wrong · A**. The demo replays [Python runs](scripts/demo_data.py) on an [English sample](examples/demo.en.txt) with simulated model replies. The quiz uses a separate human answer key.

## When should the model get involved?

Some study guides highlight the right option. Others put a numbered answer key on the last page. Some omit answers entirely. The parser looks for evidence in the document first, then spends its model call budget on uncertain questions before checking leftover text for missed questions.

Across four Word documents in this repository, the parser extracted **246 questions** and found answers for **167** without a model. That gives **67.9% answer coverage** among extracted questions. Measuring correctness and recall would require an independently labeled test set.

A dry run surfaced a less obvious cost. The default hybrid path produced **308 candidate requests** even though only 79 questions were flagged for review. It also checks leftover text and handles grouped questions. The probe counted requests locally and sent none. This makes a call limit useful even for documents with complete answer keys.

## Run the offline demo

With Python 3.10+ and [uv](https://docs.astral.sh/uv/) installed, run these commands from the repository root.

```bash
uv sync --frozen
uv run --frozen python -m scripts.showcase
```

Open `dist/demo.html` to try the quiz. The sample questions, terminal labels, and quiz interface are in Chinese. The table below follows the terminal output in order.

The [four-question fixture](examples/demo.txt) provides an answer only for the first question. The [demo](scripts/showcase.py) substitutes fixed responses for the network call while exercising the actual prompt builder, call counter, JSON parser, and validation logic. No API key is needed.

| Scenario | Simulated calls | Answers in order | Validation |
| --- | ---: | --- | --- |
| Rules only | 0 | A · — · — · — | Warning |
| Two-call budget | 2 | A · B · C · — | Warning |
| Unknown option | 3 | A · B · C · Z | Blocked |
| Valid but incorrect option | 3 | A · B · C · A | Passed |
| Correct answers | 3 | A · B · C · D | Passed |

**The last question asks how many bits are typically in a byte.** The validator rejects Z because the options run from A to D. It accepts both A (2 bits) and D (8 bits). Only D is correct. This is a regression test for the limits of structural validation. The simulated answers tell us nothing about a particular model’s accuracy.

## How it works

| Stage | Implementation | Design choice |
| --- | --- | --- |
| Ingest | [Python document readers](quizforge/ingest.py) | Normalize paragraphs, headings, tables, highlights, and supported images into document blocks. |
| Parse | [Question assembly](quizforge/parse.py) | Detect sections, match answer keys by number, and deduplicate questions. |
| Route | [LLM client](quizforge/llm.py) | Support Anthropic and OpenAI-compatible endpoints. Use targeted requests by default when configured, or extract entire sections with `--llm-parse`. |
| Check | [Validation](quizforge/validate.py) | Warn on missing answers and block structural errors such as out-of-range choices and empty groups. |
| Deliver | [HTML renderer](quizforge/render.py) and [React app](frontend/src/) | Use the same quiz data for a standalone file and a multi-quiz PWA with local progress tracking. |

The browser converter runs Python locally through Pyodide and uses rules only. The CLI can send text to a model provider when credentials are present. Use `--no-llm` to keep processing local.

## Try your own document

```bash
# Local conversion with a JSON export
uv run quizforge notes.docx --no-llm --json -o quiz.html

# Inspect document structure and review flagged questions interactively
uv run quizforge notes.docx --no-llm --diagnose --review -o reviewed.html

# Optional live run on the four-question sample. Provider charges may apply.
uv run --frozen python -m scripts.evaluate --live
```

Before the live run, configure the provider, endpoint, model, and key using [.env.example](.env.example). The OpenAI-compatible client defaults to a DeepSeek endpoint. Set the endpoint and model explicitly if using another provider. The cap limits application-level calls, so token usage and cost can still vary.

The [live smoke test](scripts/evaluate.py) sends only the English fixture’s three unanswered questions. It reports the model, exact matches against the reference letters, application calls, elapsed time, and token totals when reported by the provider. Three questions are enough to check integration, but too few to estimate general accuracy.

## Verification and limitations

```bash
uv run --frozen pytest -q
uv run --frozen python scripts/build_browser_bundle.py --check
```

- [Demo tests](tests/test_showcase.py) cover routing, budget exhaustion, invalid choices, and HTML export. [Snapshot tests](tests/test_parse_golden.py) catch changes to a real document’s parsed output.
- The parser targets Chinese study materials. Scanned PDFs require OCR before import.
- A model-supplied answer can clear the review flag. The current source field tracks who extracted the question structure, so it cannot reliably identify every model-supplied answer. Tracking answer provenance separately would make targeted review easier.
