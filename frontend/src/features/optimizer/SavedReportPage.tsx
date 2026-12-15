import { lazy, Suspense, useEffect, useState } from 'react'
import Icon from '../../components/Icon'
import { getReport } from '../../lib/api'
import type { StoredReport } from './types'

const ResultsDashboard = lazy(() => import('./ResultsDashboard'))

function SavedReportPage({ reportId }: { reportId: string }) {
  const [report, setReport] = useState<StoredReport | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    getReport(reportId)
      .then((response) => { if (active) setReport(response) })
      .catch((reason: unknown) => {
        if (active) setError(reason instanceof Error ? reason.message : 'Could not load this report.')
      })
    return () => { active = false }
  }, [reportId])

  return <div className="optimizer-shell">
    <a className="skip-link" href="#saved-report-main">Skip to saved report</a>
    <header className="optimizer-header">
      <div className="container mx-auto optimizer-header-inner">
        <a className="brand-mark" href="/#top" aria-label="TokenWise home">
          <span className="brand-icon" aria-hidden="true"><Icon name="layers" size={19} /></span>
          <span>Token<span className="brand-accent">Wise</span></span>
        </a>
        <a className="back-link" href="/optimizer">Create a new report</a>
      </div>
    </header>
    <main id="saved-report-main" className="optimizer-main">
      <div className="container mx-auto optimizer-container">
        {error
          ? <div className="catalogue-error" role="alert"><h1>Report unavailable</h1><p>{error}</p><a className="button button-outline" href="/optimizer">Return to workload form</a></div>
          : report
            ? <Suspense fallback={<p className="catalogue-loading" role="status">Loading report results…</p>}><ResultsDashboard result={report.calculated_results} report={report} /></Suspense>
            : <p className="catalogue-loading" role="status">Loading saved report…</p>}
      </div>
    </main>
    <footer className="optimizer-footer"><div className="container mx-auto"><span>TokenWise</span><span>Saved optimization report</span></div></footer>
  </div>
}

export default SavedReportPage
