# Model Tiers

## Provider model tiers

`flagship`, `mid_tier`, and `smallest` describe relative provider positioning and model family size/capability as presented in official model documentation. They are catalogue navigation labels, not independent quality scores. Each assignment needs confirmation as provider offerings change. As of the 2026-12-15 verification pass:

| Provider | Flagship | Mid-tier | Smallest | Coverage notes |
| --- | --- | --- | --- | --- |
| OpenAI | GPT-6.3 Astra | GPT-6.1 Terra | GPT-6 Luna | Names and position follow [official model list](https://developers.openai.com/api/docs/models/all). |
| Anthropic | Claude Opus 5.5 | Claude Sonnet 5.5 | Claude Haiku 5.5 | Positioning follows [model overview](https://platform.claude.com/docs/en/about-claude/models/overview). |
| Google Gemini | Gemini 3.1 Pro Preview | Gemini 3 Flash Preview | **TODO: manual review** | A smallest currently available model was not confirmed. See [official model list](https://ai.google.dev/gemini-api/docs/models). |
| Mistral | Mistral Large 4 | Mistral Small 4 | Ministral 3 (3B) | Models listed in [Mistral model catalogue](https://docs.mistral.ai/models). |
| DeepSeek | DeepSeek V4 Pro | DeepSeek V4.1 Flash | **TODO: manual review** | Public API table provided two chat model entries in this pass; a smaller API model was not verified. [Official table](https://api-docs.deepseek.com/quick_start/pricing/). |
| Groq (Llama) | Llama 3.3 70B Versatile | **TODO: manual review** | Llama 3.1 8B Instant | Current listed production model options are in [Groq production models](https://console.groq.com/docs/models); a distinct mid-tier was not confirmed. |

## Task quality tiers

No task quality tiers or scores are assigned yet. The API returns `tier: null`, `score: null`, and `status: manual_review` for all six task types for every model. Published scores were not found and independently verified under a common harness for the exact API model/version set. This avoids treating benchmark results from different versions, prompts, tools, or evaluation setups as directly comparable.

| Task type | Candidate evidence | Comparability requirement / current status |
| --- | --- | --- |
| Chat | [Chatbot Arena](https://lmarena.ai/leaderboard) human preference leaderboard | Match exact model/version and capture leaderboard date/method. Manual review; no assignments. |
| Classification / extraction | No common benchmark chosen | Use a representative, labeled task-specific dataset and report precision/recall or task-appropriate metrics. Manual review. |
| Summarisation | [SummEval](https://aclanthology.org/2021.tacl-1.24/) and [UniSumEval](https://aclanthology.org/2024.findings-emnlp.227/) | Use a matched dataset and rubric; no exact-version results verified. Manual review. |
| Code generation | [SWE-bench Verified](https://www.swebench.com/verified) | Match harness, tools, scaffold and model version; no matched result set verified. Manual review. |
| RAG / Q&A | [RAGBench (TRACe)](https://arxiv.org/abs/2407.11005) | Keep retriever, corpus and prompt fixed; no comparable model-only result verified. Manual review. |
| Agentic / multi-step | [GAIA](https://arxiv.org/abs/2311.12983) | Match tools, scaffold and execution budget; no exact-version comparable results verified. Manual review. |

## Evaluation method

Before assigning a task tier, collect dated results for the exact provider model ID and version, use a task-appropriate credible benchmark, record the dataset split, prompt, tool/scaffold, inference settings, sample count and metric, and compare results only where the evaluation setup is materially matched. Keep evidence URLs and raw scores with the assignment. A benchmark name alone does not imply a tier. No invented scores, interviews, or quality claims are included here.

## Verification history

- Model catalogue/source review: 2026-12-15.
- Quality tier evaluation: **TODO** — run matched evaluations and review evidence before assigning tiers.
