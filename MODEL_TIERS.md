# Model Tiers

## Meaning and limits

`flagship`, `mid_tier`, and `smallest` are coarse relative quality bands used by the optimizer's quality preferences. They are not numeric scores or proof that models from different providers are equivalent. The registry assigns them as **provisional engineering judgment** using provider descriptions of model capability and position. No unreported benchmark scores are filled in. Each task assessment has `status=engineering_judgment`, `score=null`, an official provider-evidence URL, and a benchmark URL that identifies a possible evaluation source rather than a result.

The code maps `frontier` to flagship candidates, `good-enough` to flagship or mid-tier candidates, and `cheapest-that-works` to all three bands. Candidates must also have verified availability and usable prices. The UI and API keep the provisional-evidence warning visible.

## Current registered family-position judgments

| Provider | Registered IDs / family positions | Public provider evidence | Scope note |
| --- | --- | --- | --- |
| OpenAI | `gpt-6.3-astra` flagship; `gpt-6.1-terra` mid-tier; `gpt-6-luna` smallest | [Current model catalogue](https://developers.openai.com/api/docs/models/all): Astra is positioned for hardest projects; Terra is described as fast/efficient; Luna as most efficient for focused, high-volume work. | This registry does not yet include GPT-6.2 Sol or other listed models. |
| Anthropic | `claude-opus-5-5` flagship; `claude-sonnet-5-5` mid-tier; `claude-haiku-5-5` smallest, except mid-tier for classification/extraction | [Model overview](https://platform.claude.com/docs/en/models/overview): Opus for long-running agentic coding/knowledge work, Sonnet for speed/capability, Haiku for high-volume classification, extraction, and routing. | Haiku's classification/extraction override is task-fit judgment, not a measured claim that it outperforms Sonnet. Claude Fable 5.2 is not yet in the registry. |
| Google Gemini | `gemini-3.1-pro-preview` flagship; `gemini-3-flash-preview` mid-tier | [Gemini models](https://ai.google.dev/gemini-api/docs/models) and [pricing](https://ai.google.dev/gemini-api/docs/pricing). | Both IDs remain listed, but Flash is described as a legacy preview; project-specific access should be confirmed. Current Gemini 4 models are not yet in the registry. |
| Mistral | `mistral-large-4` flagship; `mistral-small-4` mid-tier; `ministral-3-3b` smallest | [Mistral models](https://docs.mistral.ai/models): Large 4 is described as its most capable agentic-coding model; Small 4 is an efficient hybrid model; the 3B offering is the compact family member. | Mistral 5 Nano and Flash are not yet in the registry. |
| DeepSeek | `deepseek-v4-pro` flagship; `deepseek-flash` mid-tier | [Official model/pricing table](https://api-docs.deepseek.com/quick_start/pricing/) and [Flash 1214 update](https://api-docs.deepseek.com/updates/). | The API alias `deepseek-flash` now serves V4.1 Flash 1214; provider benchmark runs used a Claude Code harness and are not directly comparable with other providers' runs. |
| Groq-hosted Llama | `llama-3.3-70b-versatile` flagship; `llama-3.1-8b-instant` smallest | [Groq deprecations](https://console.groq.com/docs/deprecations). | Both model IDs are deprecated for free/developer plans. Availability remains `manual_review` because Groq documents an exception for enterprise committed-spend customers. Their price is still Contact Sales. They are excluded from recommendations. |

## Per-task assignments

The API assigns a tier for each supported task (`chat`, `classification-extraction`, `summarisation`, `code-generation`, `rag-qa`, and `agentic-multistep`). For each registered model, the initial assignment follows the provider-family band above; the Anthropic Haiku classification/extraction override reflects the provider's explicit use-case positioning. This is a transparent prior used to enable recommendations, not the outcome of a cross-provider benchmark.

| Task | Public benchmark candidate | What it can and cannot support today |
| --- | --- | --- |
| Chat | [Chatbot Arena](https://lmarena.ai/leaderboard) | Human preference is relevant, but no matched run, exact model/version set, or scores are embedded in this registry. |
| Classification / extraction | A fixed, labeled application dataset | Provider docs specifically position Haiku for these workloads; no common public labeled set or comparable exact-model result set is recorded. |
| Summarisation | [SummEval](https://aclanthology.org/2021.tacl-1.24/) and [UniSumEval](https://aclanthology.org/2024.findings-emnlp.227/) | The sources define useful evaluation approaches; no matched run on the deployed API model versions is recorded. |
| Code generation | [SWE-bench Verified](https://www.swebench.com/verified) | Harness, scaffold, tools, model version, and budget must match. DeepSeek's published Terminal Bench/SWE-sweep runs use its stated harness and do not provide a direct cross-provider comparison. |
| RAG / Q&A | [RAGBench (TRACe)](https://arxiv.org/abs/2407.11005) | A result must hold the retriever, corpus, and prompt constant. No such model-only comparison is recorded. |
| Agentic / multi-step | [GAIA](https://arxiv.org/abs/2311.12983) | Tool set, scaffold, and execution budget must match. Provider descriptions support only the provisional family-position judgment here. |

## Review needed before treating recommendations as validated

For validated tiers, run one documented, task-specific evaluation against exact provider model IDs and versions. Record source URL and access date, dataset and split, prompt, tools/scaffold, inference settings, sample size, metric, raw score, and uncertainty. Compare materially matched setups, and leave unsupported models/tasks at manual review. Refresh assignments when a model ID/version changes.

Until then, recommendations are explicitly provisional. They help users shortlist lower-cost candidates for their own evaluation; they do not establish equal quality, guarantee task success, or replace production acceptance testing.

## Verification history

- 2026-12-15: Initial provider-relative catalogue bands; task-quality fields left unassigned.
- 2026-12-20: Reviewed official model and pricing pages. Added explicitly labeled engineering-judgment task tiers with no numeric scores; identified newer unregistered offerings and Groq availability caveat.
