# Landing Page Copy

*Copy proposal for the existing TokenWise preview. Documentation only; application text and functionality are unchanged.*

## Hero

**Eyebrow:** A clearer view of LLM spend

**Headline (7 words):** Estimate LLM costs. Compare options with evidence.

**Subheadline (19 words):** Enter workload volumes to estimate spend from a source-attributed model catalogue, then review supported savings assumptions before you act.

**Primary CTA:** Estimate my LLM costs

**CTA destination:** `/optimizer`

**CTA context:** Preview estimate; check source dates, pricing gaps, and assumptions before using it for a decision.

**Secondary link:** See how the estimate works

## Social proof and trust

**Customer proof status: Pending.** There are no verified customer logos, testimonials, usage counts, or outcome studies available. Do not publish invented social proof. Until genuine evidence exists, use factual trust cues rather than implying customer adoption:

- Provider prices link to their listed source and registry review date.
- Models with unavailable or unverified prices are flagged for manual review.
- The backend recalculates saved reports; it does not trust client-submitted savings.
- Provider accounts are not connected, and the separate Meterline 20% scenario is labeled an assumption.

Replace this section only after obtaining permission and verifiable customer evidence.

## Five FAQs

1. **What does TokenWise do?** Enter model, request-volume, and average-token assumptions to produce a deterministic workload estimate and show supported cost scenarios. It does not ingest provider bills or connect to provider accounts.
2. **How accurate is the estimate?** It is arithmetic over your inputs and the model registry, not a forecast of an invoice. Provider prices and eligibility can change. The registry's full review is dated 2026-12-15 and a refresh is pending; verify current provider pricing before making a financial decision. Unsupported prices and quality claims are flagged rather than guessed.
3. **What happens to my workload information?** Unsaved form drafts are kept in this browser. The API receives inputs when you calculate; plain-English descriptions are sent to the configured AI service only when you explicitly choose **Extract Workloads**. Saving creates a report that anyone with its public UUID link can view. Do not include secrets or sensitive workload text. Contact details are stored separately from report data.
4. **Does TokenWise recommend a cheaper model?** Only when task-specific quality evidence and verified pricing are available. Quality tiers are currently unassigned, so model-routing recommendations may be absent. Review all assumptions before changing a production workload.
5. **Is the Meterline 20% discount available or guaranteed?** No. It is a separate hypothetical scenario in this preview, excluded from provider-optimization savings. A request records interest; it does not promise a discount or schedule a call.

## Provider coverage copy

**Section label:** Model catalogue coverage

**Providers listed:** OpenAI, Anthropic, Google Gemini, Mistral, DeepSeek, and Groq-hosted Llama models.

**Qualification:** Catalogue coverage is not an account integration. Prices or model availability can require manual review.

## Call to action and copy notes

**Closing headline:** Make your LLM cost assumptions visible.

**Closing description:** Compare workload scenarios, inspect sources, and decide what to verify next.

**CTA:** Estimate a workload

- Keep the CTA aligned with the current `/optimizer` form; do not promise savings before a supported calculation.
- Do not describe Meterline as a live offer, provider integration, or booked consultation.
- This copy proposal is not implemented in the application by Task 5.2.
