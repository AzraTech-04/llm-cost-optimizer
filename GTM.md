# Go-to-Market Plan

*Status: hypotheses only, not measured results. Three user-provided interview writeups are in CUSTOMER_CONVERSATIONS.md. Production evidence is in README.md and TESTS.md.*

## Target customers and buying triggers

The initial ICP hypothesis is a small or midsize software company already using multiple LLM models in a customer-facing product or internal workflow. Likely users are engineering leads, AI platform/ML engineers, technical founders, and finance/FinOps partners; the buyer is usually a CTO, VP Engineering, or founder who owns both model choices and a growing API bill. Prioritize teams that can describe request volume and average input/output tokens, since those are the current calculator inputs. This segment is a hypothesis to validate, not a research finding.

Buying triggers to test: a rising or hard-to-explain provider invoice; a launch that increases request volume; a model/provider price change; a request to reduce inference spend without an unacceptable quality drop; or finance/procurement asking for a forecast before approving an AI feature. TokenWise estimates user-entered workloads from a source-attributed registry. It does not connect provider accounts or ingest invoices. It offers routing recommendations using provisional engineering-judgment tiers, not benchmark-validated quality evidence.

## Search intent and communities

High-intent searches to address with useful, source-linked pages are “LLM API cost calculator,” “estimate GPT/Claude API cost,” “LLM token cost per month,” “compare LLM API pricing,” and “reduce LLM inference costs without changing quality.” The selected registry and its review date are documented in `PRICING_SOURCES.md`; avoid implying every provider model or account-specific price is represented. Create educational pages that explain the input assumptions and link directly to provider pricing sources.

Potential channels are the [MLOps Community](https://mlops.community/) practitioner network and Hacker News for a useful **Show HN** after deployment. Disclose affiliation and contribute before sharing. Hacker News asks members not to use it mainly for promotion or solicit votes/comments ([guidelines](https://news.ycombinator.com/newsguidelines.html)). Follow current rules; no audience or partnership is confirmed.

## First 100 users in 30 days, without paid marketing

Define one user as a distinct, invited person who completes at least one workload estimate and opts into feedback; do not count page views or repeat reports as new users. This is a goal, not a result. First clear the release gate: confirm a working deployment, refresh the price subset shown, and test estimate/report flows. Then recruit manually, without ads:

- **Week 1 — 15 users:** invite 30 relevant people from the founder’s professional network; ask each to try one representative workload and give 10 minutes of feedback.
- **Week 2 — 25 users:** publish one transparent cost-calculation explainer and answer relevant MLOps/community questions; invite interested practitioners, following group rules.
- **Week 3 — 30 users:** share a technical build/evaluation note and a no-pressure demo with engineering founders and AI platform leads through direct outreach and referrals.
- **Week 4 — 30 users:** repeat the channel with the best completed-estimate rate; request introductions from willing participants. Maintain a private, consent-based roster to avoid double counting. No paid ads, bought lists, or fabricated testimonials.

The 100-user goal should be reset if deployment or pricing review becomes blocked. Production URLs are listed in `README.md`; the goal remains prospective and does not imply a measured user count.

## Meterline channel and week-one measures

Meterline appears in TokenWise only as a separate 20% discount **assumption** and a request-a-call path; no real discount offer, Meterline audience, partner agreement, or owned channel is documented. Conditional channel hypothesis: if Meterline authorizes access to an existing customer/prospect newsletter or community, co-host an educational “model spend review” and link to the estimate flow. Otherwise test founder-led, one-to-one introductions to Meterline-relevant prospects. Present the 20% only as a scenario, never as a promised or available saving.

Week-one targets for this channel test: 20 qualified invitations sent; 5 replies; 3 demo/feedback conversations; 5 estimate starts; 3 completed estimates; 1 explicit Meterline follow-up request. Track invitation-to-reply, start-to-completion, and request rates, plus whether users understand that the 20% is hypothetical. These are targets, not actual results; stop and revise copy if any participant interprets the scenario as a guaranteed offer.
