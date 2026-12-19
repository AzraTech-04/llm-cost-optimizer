# Model Tiers

## Provider-relative catalogue labels

`flagship`, `mid_tier`, and `smallest` are navigation labels based on provider model-family positioning and the official model pages reviewed for the 2026-12-15 registry snapshot. They are not measured quality scores, and they do not imply equivalent quality across providers. These assignments are provisional and must be checked against current model IDs before operational use.

| Provider | Flagship | Mid-tier | Smallest | Official evidence and status |
| --- | --- | --- | --- | --- |
| OpenAI | GPT-6.3 Astra | GPT-6.1 Terra | GPT-6 Luna | [Official models](https://developers.openai.com/api/docs/models/all). Snapshot positioning; recheck current catalogue. |
| Anthropic | Claude Opus 5.5 | Claude Sonnet 5.5 | Claude Haiku 5.5 | [Model overview](https://platform.claude.com/docs/en/about-claude/models/overview). Provider family labels; not task-quality tiers. |
| Google Gemini | Gemini 3.1 Pro Preview | Gemini 3 Flash Preview | Unassigned | [Official models](https://ai.google.dev/gemini-api/docs/models). Page now lists newer Gemini 4 family entries; snapshot assignments are stale pending model refresh. |
| Mistral | Mistral Large 4 | Mistral Small 4 | Ministral 3 (3B) | [Model catalogue](https://docs.mistral.ai/models). The official catalogue now includes Mistral 5 preview entries; reassess this 2026-12-15 snapshot. |
| DeepSeek | DeepSeek V4 Pro | DeepSeek V4.1 Flash | Unassigned | [Official model/pricing table](https://api-docs.deepseek.com/quick_start/pricing/). Snapshot covers the two listed API families, not the full universe of available/open models. |
| Groq-hosted Llama | Llama 3.3 70B Versatile | Unassigned | Llama 3.1 8B Instant | [Groq supported models](https://console.groq.com/docs/models). These are hosted model offerings, not a complete Llama family classification. |

The registry's source verification date is 2026-12-15. Official provider pages were revisited on 2026-12-20 and exposed newer model entries for at least Gemini and Mistral; the listed relative tiers must therefore be treated as a historical snapshot until the model registry is refreshed. This documentation does not change provider/model IDs or prices in code.

## Task quality tiers

No model has an assigned task-quality tier or score. The API currently returns `tier: null`, `score: null`, and `status: manual_review` for each task type/model. Consequently, the optimizer does not recommend routing to alternatives based on quality at this time. This is an intentional evidence gate, not evidence that models have equal quality.

| Task type | Candidate evaluation source | Why this evidence is not yet an assignment |
| --- | --- | --- |
| Chat | [Chatbot Arena](https://lmarena.ai/leaderboard) | Exact model/version, date, sample and evaluation method must match. No current matched result set was captured. |
| Classification / extraction | No common source selected | Needs a representative labeled dataset and task-appropriate precision/recall or other metric. |
| Summarisation | [SummEval](https://aclanthology.org/2021.tacl-1.24/), [UniSumEval](https://aclanthology.org/2024.findings-emnlp.227/) | Requires a fixed dataset/rubric and exact model/version; no comparable run exists in the repository. |
| Code generation | [SWE-bench Verified](https://www.swebench.com/verified) | Harness, tools, scaffold, model version and budget must match. No matched result set exists. |
| RAG / Q&A | [RAGBench (TRACe)](https://arxiv.org/abs/2407.11005) | Retriever, corpus and prompt must be held constant. No comparable model-only results were recorded. |
| Agentic / multi-step | [GAIA](https://arxiv.org/abs/2311.12983) | Tools, scaffold, execution budget and model version must match. No matched results were recorded. |

## Assignment and review rationale

Before assigning tiers, run a documented evaluation for exact provider model IDs and versions. Record source/evaluation URL, access date, dataset and split, prompt, tools/scaffold, inference settings, sample size, metric, raw score, and uncertainty. Compare only materially matched setups. A benchmark name or provider marketing description alone does not establish a tier. Refresh these assignments whenever the deployed model version or benchmark method changes.

## Verification history

- 2026-12-15: Provider-relative labels and benchmark candidates recorded from official model pages and named evaluation sources. No task-quality assignments made.
- 2026-12-20: Official catalogues spot-checked; newer Gemini and Mistral entries show that the relative tier table needs refresh. No benchmark runs or score assignments were performed.
