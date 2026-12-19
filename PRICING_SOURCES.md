# Pricing Sources

## Verification policy

Prices are USD per 1 million tokens unless a source specifies another unit. The repository's recorded full registry review date is **2026-12-15**. Official source pages were revisited on **2026-12-20** to validate the URLs and identify freshness issues, not to reconcile every rate into the code registry. The registry snapshot is therefore historical and must not be described as fully price-verified on 2026-12-20. Missing, sales-only, or unresolved values stay null with `manual_review`; null never means free.

## Official provider sources and recorded coverage

| Provider | Official pricing source | Official model source | Registry treatment |
| --- | --- | --- | --- |
| OpenAI | [API pricing](https://developers.openai.com/api/docs/pricing) | [Models](https://developers.openai.com/api/docs/models/all) | Registry snapshot covers GPT-6.3 Astra, GPT-6.1 Terra, and GPT-6 Luna. The current official pricing page also has speed tiers, long-context rates, and additional models; stored values have not been reconciled against the 2026-12-20 page review. |
| Anthropic | [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing) | [Model overview](https://platform.claude.com/docs/en/about-claude/models/overview) | Snapshot covers Opus 5.5, Sonnet 5.5, and Haiku 5.5. Official pricing page revisited 2026-12-20; current rates and model list still require reconciliation. Conditional rates remain conditional and unresolved rows remain `manual_review`. |
| Google Gemini | [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing) | [Gemini models](https://ai.google.dev/gemini-api/docs/models) | Snapshot covers Gemini 3.1 Pro Preview and Gemini 3 Flash Preview. Official pages now redirect to AI Studio documentation and list Gemini 4 and other newer model names; older registry rows require model-ID, availability, and price re-verification. |
| Mistral | [Inference pricing](https://docs.mistral.ai/inference/pricing) | [Models](https://docs.mistral.ai/models) | Snapshot covers Large 4, Small 4, and Ministral 3 (3B). Official documentation includes newer Mistral 5 preview models as of the 2026-12-20 review. Existing rows and prices need re-verification; missing cached rates remain null. |
| DeepSeek | [API pricing and model details](https://api-docs.deepseek.com/quick_start/pricing/) | Same official pricing/model table | Snapshot covers V4 Pro and V4.1 Flash peak/off-peak input, output, and cache-hit prices. The official page identifies versioned model IDs and a time schedule; reconcile exact IDs/rates before treating the registry as current. No batch discount was verified in the snapshot. |
| Groq (Llama hosting) | [Supported models and rates](https://console.groq.com/docs/models) and [batch](https://console.groq.com/docs/batch) | [Supported models](https://console.groq.com/docs/models) | Snapshot Llama 3.3 70B Versatile and Llama 3.1 8B Instant rows list Contact Sales synchronous rates, so numeric fields remain null/manual review. Verify exact model IDs, batch prices, and the no-stacking rule before using a batch estimate. |

## Feature pricing and eligibility

Feature eligibility is model-specific and is represented separately from numeric pricing in the API. The registry links cache and batch evidence where available. Groq prompt caching for these Llama IDs is marked unsupported based on the [prompt caching documentation](https://console.groq.com/docs/prompt-caching). Any unverified status must be reviewed before use.

## Pricing assumptions

- No pricing is extrapolated from a competitor or another model.
- Conditional long-context, time-of-day, cache-write, cache-storage and batch schedules are not flattened into a single assumed price.
- A missing value is not zero. `manual_review` and `unsupported` are distinct statuses.
- The registry feeds the implemented deterministic cost engine; it is reference data, not a live provider price feed.
- **Full registry refresh is pending as of 2026-12-20.** Official provider pages have advanced beyond the 2026-12-15 snapshot, including newer Mistral and Gemini model listings and changed pricing presentations. The source URLs remain primary references, but not every stored number was rechecked on 2026-12-20.

## Update history

- 2026-12-15: Initial source-backed registry for the six requested providers. Some model tier coverage, feature eligibility and rates remain explicitly marked for manual review.
- 2026-12-20: Revisited official pricing/model source pages and confirmed the links; identified that the model registry snapshot is no longer current. No registry values were silently changed; a complete rate and model-ID audit remains pending.
