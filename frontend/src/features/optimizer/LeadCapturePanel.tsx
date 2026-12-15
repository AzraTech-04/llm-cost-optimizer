import { useState, type FormEvent } from 'react'
import { postLead } from '../../lib/api'
import type { LeadIntent, MonthlySpendBand } from './types'

const spendBands: { value: MonthlySpendBand; label: string }[] = [
  { value: 'under_100', label: 'Under $100' },
  { value: '100_to_999', label: '$100–$999' },
  { value: '1000_to_9999', label: '$1,000–$9,999' },
  { value: '10000_plus', label: '$10,000 or more' },
  { value: 'prefer_not_to_say', label: 'Prefer not to say' },
]

const intentContent: Record<LeadIntent, { title: string; description: string; submit: string }> = {
  save_report: {
    title: 'Save My Report',
    description: 'Email yourself a link to this saved report.',
    submit: 'Save My Report',
  },
  meterline_call: {
    title: 'Request a Meterline Call',
    description: 'Record a request for Meterline to follow up. This does not schedule a call.',
    submit: 'Request a Call',
  },
  price_drop_alert: {
    title: 'Request Price-Drop Updates',
    description: 'Record interest in future price-drop updates. An automatic alert is not active yet.',
    submit: 'Request Updates',
  },
}

function successText(
  status: 'created' | 'duplicate',
  emailStatus: 'sent' | 'failed' | 'not_configured' | 'not_attempted',
  intent: LeadIntent,
): string {
  if (status === 'duplicate') return 'This request is already saved for this report and request type.'
  if (emailStatus === 'sent') {
    if (intent === 'meterline_call') return 'Your call request is recorded and the report link was emailed. A call is not scheduled automatically.'
    if (intent === 'price_drop_alert') return 'Your update request is recorded and the report link was emailed. Automatic price alerts are not active yet.'
    return 'Your report link has been emailed.'
  }
  if (emailStatus === 'failed') return 'Your request is saved, but we could not email the report link. Open the saved report below.'
  return 'Your request is saved. Email delivery is not configured; open the saved report below.'
}

function LeadCapturePanel({ reportId, intent }: { reportId: string; intent: LeadIntent }) {
  const [email, setEmail] = useState('')
  const [company, setCompany] = useState('')
  const [role, setRole] = useState('')
  const [spendBand, setSpendBand] = useState<MonthlySpendBand | ''>('')
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState<{ intent: LeadIntent; message: string } | null>(null)
  const [error, setError] = useState<{ intent: LeadIntent; message: string } | null>(null)
  const content = intentContent[intent]

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setLoading(true)
    setError(null)
    setSuccess(null)
    try {
      const result = await postLead({
        report_id: reportId,
        intent,
        email: email.trim(),
        company: company.trim() || null,
        role: role.trim() || null,
        monthly_spend_band: spendBand || null,
      })
      setSuccess({ intent, message: successText(result.status, result.email_status, intent) })
    } catch (reason) {
      setError({
        intent,
        message: reason instanceof Error ? reason.message : 'Could not save your request. Please try again.',
      })
    } finally {
      setLoading(false)
    }
  }

  return <section id="lead-capture" className="lead-capture-panel" aria-labelledby="lead-capture-title">
    <div className="lead-capture-heading">
      <p className="section-eyebrow">KEEP THIS REPORT</p>
      <h2 id="lead-capture-title">{content.title}</h2>
      <p>{content.description}</p>
    </div>
    <form className="lead-capture-form" onSubmit={(event) => void submit(event)} aria-busy={loading}>
      <label htmlFor="lead-email">Email <span aria-hidden="true">*</span></label>
      <input id="lead-email" name="email" type="email" autoComplete="email" required maxLength={320} value={email} onChange={(event) => setEmail(event.target.value)} />

      <label htmlFor="lead-company">Company <span className="optional-label">Optional</span></label>
      <input id="lead-company" name="company" autoComplete="organization" maxLength={200} value={company} onChange={(event) => setCompany(event.target.value)} />

      <label htmlFor="lead-role">Role <span className="optional-label">Optional</span></label>
      <input id="lead-role" name="role" autoComplete="organization-title" maxLength={120} value={role} onChange={(event) => setRole(event.target.value)} />

      <label htmlFor="lead-spend-band">Monthly LLM spend <span className="optional-label">Optional</span></label>
      <select id="lead-spend-band" name="monthly_spend_band" value={spendBand} onChange={(event) => setSpendBand(event.target.value as MonthlySpendBand | '')}>
        <option value="">Choose a spend band</option>
        {spendBands.map((band) => <option key={band.value} value={band.value}>{band.label}</option>)}
      </select>

      <p className="lead-privacy-note">Your contact details are stored privately with this report reference and are not included in its public report data.</p>
      {error?.intent === intent && <p className="lead-error" role="alert">{error.message}</p>}
      {success?.intent === intent && <div className="lead-success" role="status" aria-live="polite"><p>{success.message}</p><a href={`/report/${reportId}`}>Open saved report</a></div>}
      <button className="button button-primary" type="submit" disabled={loading}>
        {loading ? 'Saving…' : content.submit}
      </button>
    </form>
  </section>
}

export default LeadCapturePanel
