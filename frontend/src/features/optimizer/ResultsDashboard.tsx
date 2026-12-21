import { useEffect, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import Icon from '../../components/Icon'
import LeadCapturePanel from './LeadCapturePanel'
import type { LeadIntent, LeverResult, MoneyValue, OptimizeResult, StoredReport, WorkloadResult } from './types'

const currency = (value: MoneyValue) => new Intl.NumberFormat('en-US', {
  style: 'currency',
  currency: 'USD',
  maximumFractionDigits: 2,
}).format(Number(value))

const tokenRate = (value: MoneyValue) => new Intl.NumberFormat('en-US', {
  style: 'currency',
  currency: 'USD',
  maximumFractionDigits: 6,
}).format(Number(value))

const percent = (value: MoneyValue) => `${Number(value).toFixed(1)}%`

const leverLabels: Record<string, string> = {
  downgrade_routing: 'Model routing',
  caching: 'Caching',
  batch: 'Batch processing',
  committed_capacity: 'Committed capacity',
}

function SummaryCard({ label, value, note, emphasis = false }: { label: string; value: string; note?: string; emphasis?: boolean }) {
  return <article className={`result-summary-card${emphasis ? ' result-summary-highlight' : ''}`}>
    <p>{label}</p><strong>{value}</strong>{note && <span>{note}</span>}
  </article>
}

function LeverChart({ contributions }: { contributions: LeverResult[] }) {
  const [mounted, setMounted] = useState(false)
  useEffect(() => setMounted(true), [])
  const data = contributions.map((item) => ({
    name: leverLabels[item.name] ?? item.name,
    savings: Number(item.monthly_savings_usd),
    status: item.status,
  }))
  const hasSavings = data.some((item) => item.savings > 0)

  return <section className="results-panel" aria-labelledby="savings-chart-title">
    <div className="results-panel-heading">
      <div><p className="section-eyebrow">SAVINGS BREAKDOWN</p><h2 id="savings-chart-title">What contributes to savings</h2></div>
      <span>Monthly · USD</span>
    </div>
    <div className="savings-chart" role="img" aria-label={hasSavings ? 'Bar chart of monthly savings by optimization lever' : 'No monthly savings contributions are available'}>
      {mounted ? <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ top: 8, right: 20, bottom: 8, left: 16 }}>
          <CartesianGrid stroke="#e8efeb" horizontal={false} />
          <XAxis type="number" tickFormatter={(value: number) => `$${value}`} tick={{ fill: '#71827a', fontSize: 11 }} />
          <YAxis type="category" dataKey="name" width={142} tick={{ fill: '#314a4f', fontSize: 11 }} />
          <Tooltip formatter={(value) => currency(Number(value))} />
          <Bar dataKey="savings" name="Monthly savings" fill="#16845b" radius={[0, 5, 5, 0]} />
        </BarChart>
      </ResponsiveContainer> : <p className="chart-loading" role="status">Preparing savings chart…</p>}
    </div>
    {!hasSavings && <p className="chart-empty-note">No verified optimization lever produced savings for these workloads.</p>}
    <ul className="lever-legend">
      {contributions.map((item) => <li key={item.name}>
        <span>{leverLabels[item.name] ?? item.name}</span><strong>{currency(item.monthly_savings_usd)}</strong>
      </li>)}
    </ul>
  </section>
}

function RecommendationTable({ workload }: { workload: WorkloadResult }) {
  if (!workload.recommendations.length) {
    return <p className="recommendation-empty">No cheaper available model meets the selected provisional quality tier for this task. {workload.manual_review.join(' ')}</p>
  }
  return <div className="recommendation-table-wrap">
    <table className="recommendation-table">
      <thead><tr><th>Model</th><th>Est. monthly price</th><th>Quality tier</th><th>Trade-offs</th></tr></thead>
      <tbody>{workload.recommendations.map((model) => <tr key={`${model.provider}-${model.model}`}>
        <td><strong>{model.model_name}</strong><span>{model.provider}</span></td>
        <td>{currency(model.estimated_monthly_cost_usd)}<span>Input {tokenRate(model.input_price_usd_per_million)} / output {tokenRate(model.output_price_usd_per_million)} per 1M</span></td>
        <td><span className="tier-pill">{model.tier.replace('_', ' ')}</span><small>{model.quality_evidence}</small></td>
        <td><ul>{model.tradeoffs.map((tradeoff) => <li key={tradeoff}>{tradeoff}</li>)}</ul></td>
      </tr>)}</tbody>
    </table>
  </div>
}

function WorkloadCard({ workload, index }: { workload: WorkloadResult; index: number }) {
  return <article className="result-workload-card">
    <div className="result-workload-heading">
      <div><span className="workload-index">{String(index + 1).padStart(2, '0')}</span><div><h3>Workload {index + 1}</h3><p>{workload.provider} · {workload.model}</p></div></div>
      <div className="result-workload-savings"><span>Monthly savings</span><strong>{currency(workload.monthly_savings_usd)}</strong></div>
    </div>
    <div className="workload-cost-strip">
      <span>Current <strong>{currency(workload.current_monthly_cost_usd)}</strong></span>
      <Icon name="arrow-right" size={15} />
      <span>Optimized <strong>{currency(workload.optimized_monthly_cost_usd)}</strong></span>
    </div>
    <h4>Top eligible model alternatives</h4>
    <RecommendationTable workload={workload} />
    <details className="workload-reasons">
      <summary>Optimization reasons and review notes</summary>
      <ul>{workload.levers.map((lever) => <li key={lever.name}><strong>{leverLabels[lever.name] ?? lever.name}:</strong> {lever.explanation}</li>)}</ul>
      {workload.manual_review.length > 0 && <ul className="manual-review-list">{workload.manual_review.map((item) => <li key={item}>{item}</li>)}</ul>}
    </details>
  </article>
}

function ReportShareActions({ reportId }: { reportId: string }) {
  const [message, setMessage] = useState('')
  const reportPath = `/report/${reportId}`
  const absoluteUrl = typeof window === 'undefined' ? '' : `${window.location.origin}${reportPath}`
  const encodedUrl = encodeURIComponent(absoluteUrl || reportPath)

  async function copyReportLink() {
    try {
      if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable')
      await navigator.clipboard.writeText(`${window.location.origin}${reportPath}`)
      setMessage('Report link copied.')
    } catch {
      setMessage('Copy is unavailable in this browser. You can copy the URL from the address bar.')
    }
  }

  return <div className="report-share-actions" aria-label="Share this report">
    <button className="button button-outline" type="button" onClick={() => void copyReportLink()}>Copy Link</button>
    <a className="button button-outline" href={`https://www.linkedin.com/sharing/share-offsite/?url=${encodedUrl}`} target="_blank" rel="noreferrer">LinkedIn</a>
    <a className="button button-outline" href={`https://twitter.com/intent/tweet?url=${encodedUrl}&text=${encodeURIComponent('Potential LLM savings, analyzed with TokenWise.')}`} target="_blank" rel="noreferrer">Share on X</a>
    <span className="sr-only" role="status" aria-live="polite">{message}</span>
  </div>
}

function ResultsDashboard({ result, onEdit, report }: { result: OptimizeResult; onEdit?: () => void; report?: Pick<StoredReport, 'id' | 'created_at' | 'pricing_catalogue_version'> }) {
  const [leadIntent, setLeadIntent] = useState<LeadIntent>('save_report')
  const monthlySavings = Number(result.monthly_savings_usd)
  const highSavings = monthlySavings > 1000
  const lowSavings = monthlySavings < 50 || monthlySavings === 0

  function selectLeadIntent(intent: LeadIntent) {
    setLeadIntent(intent)
    document.getElementById('lead-capture')?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }

  return <div className="results-dashboard">
    <div className="results-title-row">
      <div><p className="section-eyebrow">YOUR OPTIMIZATION RESULTS</p><h1>Here’s your cost picture.</h1><p>Based on the workload details you provided and the current source-attributed registry.</p>
        {report && <><p className="saved-report-meta">Saved report <code>{report.id}</code> · Catalogue {report.pricing_catalogue_version} · {new Date(report.created_at).toLocaleString()}</p><ReportShareActions reportId={report.id} /></>}
      </div>
      {onEdit && <button className="button button-outline" type="button" onClick={onEdit}><Icon name="arrow-left" size={15} /> Edit workloads</button>}
    </div>

    <section className="result-summary-grid" aria-label="Monthly cost summary">
      <SummaryCard label="Current monthly cost" value={currency(result.monthly_current_cost_usd)} />
      <SummaryCard label="Optimized monthly cost" value={currency(result.monthly_optimized_cost_usd)} />
      <SummaryCard label="Potential monthly savings" value={currency(result.monthly_savings_usd)} note={`${percent(result.monthly_savings_percent)} from current`} emphasis />
      <SummaryCard label="Potential annual savings" value={currency(result.annual_savings_usd)} note="Provider optimization scenario" />
    </section>

    <section className={`results-outcome ${highSavings ? 'outcome-high' : lowSavings ? 'outcome-low' : 'outcome-mid'}`} aria-live="polite">
      <div><strong>{highSavings ? 'Meaningful savings opportunity' : lowSavings ? 'Your current setup looks efficient' : 'Some savings may be available'}</strong>
        <p>{highSavings ? 'This estimate exceeds $1,000 per month. Talk with Meterline about the separate discount scenario below.' : lowSavings ? 'Estimated savings are below $50 per month, or no supported savings were found. Request future price-drop updates below; automatic alerts are not active yet.' : 'Review the eligible options and assumptions before making a change.'}</p>
      </div>
      {highSavings
        ? <button className="button button-primary" type="button" onClick={() => selectLeadIntent('meterline_call')}>Request a Meterline call <Icon name="arrow-up-right" size={15} /></button>
        : lowSavings
          ? <button className="button button-outline" type="button" onClick={() => selectLeadIntent('price_drop_alert')}>Request price-drop updates <Icon name="arrow-right" size={15} /></button>
          : null}
    </section>

    <section className="meterline-card" aria-labelledby="meterline-title">
      <div className="meterline-icon" aria-hidden="true"><Icon name="spark" size={19} /></div>
      <div className="meterline-copy"><p className="section-eyebrow">SEPARATE METERLINE SCENARIO</p><h2 id="meterline-title">Additional {percent(result.meterline_discount_percent)} discount assumption</h2>
        <p>This is shown separately from provider optimization and is not included in the savings above.</p>
      </div>
      <div className="meterline-figures"><span>Additional monthly reduction <strong>{currency(result.meterline_monthly_additional_savings_usd)}</strong></span><span>Estimated monthly cost after assumption <strong>{currency(result.monthly_cost_after_meterline_discount_usd)}</strong></span><span>Additional annual reduction <strong>{currency(result.meterline_annual_additional_savings_usd)}</strong></span></div>
      <p className="contact-pending">A request records your interest. It does not schedule a call automatically.</p>
    </section>

    <LeverChart contributions={result.lever_contributions} />

    <section className="results-panel" aria-labelledby="workload-results-title">
      <div className="results-panel-heading"><div><p className="section-eyebrow">WORKLOAD DETAIL</p><h2 id="workload-results-title">Recommendations by workload</h2></div><span>{result.workloads.length} workload{result.workloads.length === 1 ? '' : 's'}</span></div>
      <div className="result-workload-list">{result.workloads.map((workload, index) => <WorkloadCard key={workload.workload_id} workload={workload} index={index} />)}</div>
    </section>

    <section className="results-panel explanation-panel" aria-labelledby="optimization-order-title">
      <div className="results-panel-heading"><div><p className="section-eyebrow">HOW TO READ THIS</p><h2 id="optimization-order-title">Optimization order and assumptions</h2></div></div>
      <ol className="optimization-order">{result.optimization_order.map((step) => <li key={step}>{step}</li>)}</ol>
      <h3>Assumptions</h3><ul className="assumptions-list">{result.assumptions.map((assumption) => <li key={assumption}>{assumption}</li>)}</ul>
    </section>

    {report && <LeadCapturePanel reportId={report.id} intent={leadIntent} />}
  </div>
}

export default ResultsDashboard
