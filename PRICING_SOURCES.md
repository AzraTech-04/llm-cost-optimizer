# Pricing Sources

## Verification policy

Prices are USD per 1 million tokens unless the provider states otherwise. The registered values below were checked against provider pages on **2026-12-20** and describe the listed API model IDs and modes. They are published list prices, not account-specific quotes. Missing, sales-only, unsupported, or unmodelled values remain unavailable; null never means free.

## Registered model review

| Provider / registered models | Official source | Current registry treatment and limits |
| --- | --- | --- |
| OpenAI: GPT-6.3 Astra, GPT-6.1 Terra, GPT-6 Luna | [API pricing](https://developers.openai.com/api/docs/pricing), [model catalogue](https://developers.openai.com/api/docs/models/all) | Standard short-context input/output remain $8/$40, $1/$5, and $0.10/$0.50. Cached input, cache writes, and Batch rates are recorded from the standard table. Long-context pricing begins above 272K input tokens; the current engine rejects requests past that threshold because its long-context rates are not represented. |
| Anthropic: Claude Opus 5.5, Sonnet 5.5, Haiku 5.5 | [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing), [model overview](https://platform.claude.com/docs/en/models/overview) | Opus is $4/$20 and Sonnet $2/$10. Haiku is $0.10/$0.50 through 100K prompt tokens and $0.50/$2.50 above 100K; the registry values were corrected to those rates. Cache and 50% Batch terms are represented; review the provider schedule before applying features to long prompts. |
| Google: Gemini 3.1 Pro Preview, Gemini 3 Flash Preview | [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing), [models](https://ai.google.dev/gemini-api/docs/models) | Pro is $2/$12 through 200K prompt tokens and $4/$18 above; its cache rates are recorded. Flash's paid standard text rates are $0.50/$3.00 with $0.05 cached input; these were added to the registry. Flash is currently described as a legacy preview, so confirm project access. Feature and Batch rates not represented in the schema stay out of estimates. |
| Mistral: Large 4, Small 4, Ministral 3 (3B) | [Inference pricing](https://docs.mistral.ai/inference/pricing), [models](https://docs.mistral.ai/models) | Registered standard input/output values match the listed $0.70/$2.10, $0.15/$0.60, and $0.10/$0.10 rates. A dash for cached input is unavailable, not zero. Batch eligibility remains manual review. Mistral 5 Nano and Flash are newer offerings not included in the registry. |
| DeepSeek: V4 Pro, `deepseek-flash` | [API pricing and model IDs](https://api-docs.deepseek.com/quick_start/pricing/), [V4.1 Flash 1214 update](https://api-docs.deepseek.com/updates/) | V4 Pro is V4-Pro-0813 at peak $1.32/$3.96; `deepseek-flash` now resolves to V4.1-Flash-1214 at peak $0.30/$1.20. Off-peak and cache-hit rates remain recorded separately. The alias's serving version was updated in the registry; the API alias and published prices remain unchanged. Provider benchmark scores are harness-specific. |
| Groq-hosted Llama 3.3 70B Versatile and Llama 3.1 8B Instant | [Groq model catalogue](https://console.groq.com/docs/models), [deprecations](https://console.groq.com/docs/deprecations) | Public synchronous prices are Contact Sales. Groq announced deprecation for free/developer plans with shutdown on 2026-08-16, while documenting an enterprise committed-spend exception. Availability is therefore manual review and neither model can enter recommendations until account availability and price are confirmed. |

## Availability and catalogue scope

Provider pages currently list newer models that are not registered here, including OpenAI GPT-6.2 Sol, Claude Fable 5.2, Gemini 4 Carbon/Neon/Helium, and Mistral 5 Nano/Flash. The registry is a selected catalogue, not a complete provider inventory. New models should be added only after their exact API IDs, availability, complete supported price modes, and source date are checked. The model registry's `verified_on` snapshot is now 2026-12-20 for the rows reviewed here.

## Feature prices and calculation limits

- Cache, Batch, long-context, and schedule-based rates are model-specific. A feature is used only when both its rate and eligibility are represented and marked verified.
- DeepSeek peak prices are the baseline estimate; off-peak prices are exposed but not assumed.
- Gemini's free-tier terms and tool/grounding charges are not interchangeable with paid token list prices; grounding is not included in current cost estimates.
- OpenAI requests above 272K input tokens are rejected instead of being priced at the short-context rate.
- Groq rows retain null prices and are excluded from optimization until access and a real contract price are confirmed.
- No model price is inferred from another model, provider, or marketing tier. The separate 20% commitment and Meterline discounts remain explicit assumptions, not provider list prices or quotes.

## Update history

- 2026-12-15: Initial source-attributed selected registry.
- 2026-12-20: Rechecked official provider pages; corrected Haiku and Gemini Flash standard rates, advanced the DeepSeek Flash serving version, recorded Groq's deprecation caveat, and documented new offerings outside the current registry and long-context limits.
