# Pricing Sources

## Verification policy

Prices are USD per 1 million tokens unless a source specifies another unit. Sources below were checked on **2026-12-15**. The registry records conditional schedules as conditions and keeps missing, sales-only, or unresolved values null with `manual_review`; null never means free. Prices can change and must be rechecked before any estimate or customer quote.

## Official provider sources and recorded coverage

| Provider | Official pricing source | Official model source | Registry treatment |
| --- | --- | --- | --- |
| OpenAI | [API pricing](https://developers.openai.com/api/docs/pricing) | [Models](https://developers.openai.com/api/docs/models/all) | GPT-6.3 Astra, GPT-6.1 Terra, GPT-6 Luna include published input/output, cached input, 30-minute and 12-hour cache-write rates, and batch rates. The source values are stored directly in `backend/app/services/model_registry.py`. Checked 2026-12-15. |
| Anthropic | [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing) | [Model overview](https://platform.claude.com/docs/en/about-claude/models/overview) | Opus 5.5 and Sonnet 5.5 list base, cache-read, cache-write multipliers and 50% batch rates. Haiku 5.5 rates vary by prompt length; its recorded rates are conditional and status is `manual_review` pending complete schedule validation. Checked 2026-12-15. |
| Google Gemini | [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing) | [Gemini models](https://ai.google.dev/gemini-api/docs/models) | Gemini 3.1 Pro Preview records standard and >200K prompt rates, cached input and cache storage. Gemini 3 Flash Preview rates were not confirmed in this pass and remain null/manual review. Checked 2026-12-15. |
| Mistral | [Inference pricing](https://docs.mistral.ai/inference/pricing) | [Models](https://docs.mistral.ai/models) | Large 4, Small 4 and Ministral 3 (3B) base rates are recorded. A source dash for cached price remains null. Batch eligibility/discount needs model-specific review. Checked 2026-12-15. |
| DeepSeek | [API pricing](https://api-docs.deepseek.com/quick_start/pricing/) | Same official pricing/model table | V4 Pro and V4.1 Flash record peak and off-peak input, output and cache-hit prices. The schedule is UTC. No batch discount was verified. Checked 2026-12-15. |
| Groq (Llama hosting) | [Production models](https://console.groq.com/docs/models) and [batch](https://console.groq.com/docs/batch) | [Production models](https://console.groq.com/docs/models) | Llama 3.3 70B Versatile and Llama 3.1 8B Instant are listed. Synchronous rates are Contact Sales, so numeric price fields remain null/manual review. Batch documentation states 50% lower pricing; numeric batch rates remain unavailable. Checked 2026-12-15. |

## Feature pricing and eligibility

Feature eligibility is model-specific and is represented separately from numeric pricing in the API. The registry links cache and batch evidence where available. Groq prompt caching for these Llama IDs is marked unsupported based on the [prompt caching documentation](https://console.groq.com/docs/prompt-caching). Any unverified status must be reviewed before use.

## Pricing assumptions

- No pricing is extrapolated from a competitor or another model.
- Conditional long-context, time-of-day, cache-write, cache-storage and batch schedules are not flattened into a single assumed price.
- A missing value is not zero. `manual_review` and `unsupported` are distinct statuses.
- The registry is reference data only; no cost calculation is implemented.

## Update history

- 2026-12-15: Initial source-backed registry for the six requested providers. Some model tier coverage, feature eligibility and rates remain explicitly marked for manual review.
