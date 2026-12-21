# Product Metrics

*Measurement plan, not a report of existing traction. Production integrations were user-confirmed on 2026-12-20, but no analytics instrumentation or measured business results are documented. Do not interpret targets below as actual business results.*

## North Star

**Monthly completed workload estimates:** count distinct successfully created report UUIDs whose server-side calculation completed in the UTC calendar month. This measures a user reaching the product's core outcome: receiving a saved, inspectable workload estimate. It does not equal unique people or prove savings, since the current application has no account identity and multiple reports may belong to one person. Exclude internal/test reports using a documented test flag or separate environment; do not infer user identity from IP addresses.

## Three input metrics

1. **Pilot activation rate:** distinct consenting invited participants who complete at least one estimate ÷ invited participants who received the pilot invitation. During a small pilot, maintain a private invite roster and record completion with participant permission; the app has no signup/identity tracking today.
2. **Estimate completion rate:** successful saved-report creations ÷ optimizer sessions that start an estimate. This requires a minimal `estimate_started` event; the current app does not emit analytics events. Add only after defining notice/consent and retention.
3. **Qualified follow-up rate:** distinct `meterline_call` lead requests ÷ saved reports. If production lead storage is enabled, aggregate the intent field from the leads table; keep email and company details out of the metric. Treat price-alert interest separately because automatic alerts are not active.

## Instrumentation and review

No analytics instrumentation or measured event stream is documented. The user confirmed production Supabase report storage/retrieval, but this does not verify analytics events. For an initial consent-based pilot, record the three metrics in a restricted manual spreadsheet using anonymous participant codes and weekly counts. When instrumentation is approved, emit only event name, UTC timestamp, environment, and a random session/report identifier for `estimate_started`, `report_created`, and the relevant lead intent. Do not send prompts, workload values, model choices, provider bills, email addresses, company names, IP addresses, or report contents to an analytics vendor. Keep raw operational records in their intended backend stores and publish only aggregate counts.

Review weekly during the first 30-day acquisition test. Record numerator, denominator, sample size, source, and date so that small samples are not mistaken for a stable conversion rate. The backend report store can supply saved-report counts only after deployment and database access have been verified; source code alone is not evidence of live events.

## Pivot threshold

After the first **100 qualified pilot invitees** have had 30 days to try the preview, trigger an ICP/onboarding review if **fewer than 20 complete a saved estimate**, or if **fewer than 5 of 10 completed discovery interviews** describe a recurring cost-review problem and agree to a second evaluation. This is a prospective decision rule, not a measured result. If triggered, pause broad acquisition, review interview evidence, and revise the target user or core value proposition before adding integrations.
