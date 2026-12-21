# Unit Economics

*All prices, costs, conversion rates, churn, and CAC below are planning assumptions for a possible paid TokenWise service. They are not observed business results. TokenWise currently has no checkout, subscription billing, customer cohort, or measured willingness-to-pay.*

## Proposed pricing and contract assumptions

Use a single initial team plan for the scenario: **$499 per organization per month net realized revenue**, with a proposed 12-month initial term billed monthly. The $499 is an average realized monthly contract value assumption, not an approved price. Validate value and willingness-to-pay in customer interviews before offering it. Assume 1% monthly equivalent logo attrition for cohort planning; this is a planning proxy for renewal loss, not a measured churn rate. Exclude taxes and payment fees from the simplified calculations below.

## Contribution margin and CAC assumptions

Assume variable cost of service of **$125 per paid organization per month**, covering allocated hosting/database/storage, email, AI-intake usage, and support needed to serve that account. On these assumptions:

- Monthly gross profit = `$499 − $125 = $374`.
- Gross margin = `$374 ÷ $499 = 74.95%` (about **75%**).
- Production integration checks were user-confirmed, but no invoices or measured per-customer costs were supplied to validate the $125 assumption. The application's shared AI-intake budget cap is $5/day ($150 in a 30-day month) per configured deployment; it does not establish total hosting cost or per-customer cost. Re-estimate COGS from actual provider, database, hosting, email, and support costs before setting prices.

| Acquisition channel | Assumed loaded CAC | Basis for assumption | Gross-profit payback |
| --- | ---: | --- | ---: |
| Founder/community outreach | $100 | Two hours of founder time at $50/hour per paid account | `$100 ÷ $374 = 0.27 months` |
| Educational search content | $250 | Five hours of research/writing at $50/hour per account attributed | `$250 ÷ $374 = 0.67 months` |
| Customer referral | $150 | Assumed $100 referral benefit plus $50 handling/time | `$150 ÷ $374 = 0.40 months` |
| Meterline partner channel | $899 | Assumed 15% of first-year contract value (`$499 × 12 × 15%`) | `$899 ÷ $374 = 2.40 months` |

These are scenario CACs, not measured acquisition costs; loaded CAC excludes product development and general company overhead. The Meterline commission assumes an authorized commercial relationship that has not been established.

## Funnel and $1M ARR scenario by month 18

Assume 10,000 qualified website visitors over 18 months, 20% creating an account or trial (`2,000`), 30% reaching an activated state by completing a valid estimate (`600`), and 31% of activated accounts converting to paid (`186` gross paid accounts). These rates are illustrative and have no baseline data. The current preview has no account or payment flow, so the funnel would require a future commercial offering and compliant analytics.

With 1% monthly equivalent attrition and gross additions spread approximately evenly, each monthly cohort contributes about 16.54 surviving-account months by month 18: `sum(0.99^n, n=0…17) ≈ 16.54`. At roughly 10.2 new accounts/month, the ending base is approximately `10.2 × 16.54 = 168.7` active accounts. Required paid adds are about 184 over the period; the assumed funnel yields 186.

ARR calculation at the target: `168 active organizations × $499/month × 12 = $1,005,984 ARR`. This is a target-case projection, before taxes, payment fees, churn variability, discounts, failed payments, and sales-cycle delays. If the funnel misses its assumptions, the $1M target is not achieved. No customer revenue or business performance is claimed.

## Validation gates

Before relying on this model, use the interview notes in CUSTOMER_CONVERSATIONS.md as qualitative input, validate willingness-to-pay with a clear scope, measure actual activation-to-paid conversion, and replace estimated COGS/CAC with invoices and time logs. Recalculate margin and the month-18 customer requirement after the first real cohorts; do not use the Meterline 20% calculator scenario as proof of a commercial offer.
