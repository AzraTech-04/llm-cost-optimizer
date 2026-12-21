import { lazy, Suspense, useEffect, useState, type FormEvent } from 'react'
import Icon from '../../components/Icon'
import { getModels, postIntake, postReport } from '../../lib/api'
import { modelTierLabels, providers, qualityPreferences, taskTypes } from './catalogue'
import FormField from './FormField'
import { createEmptyWorkload, fromExtractedWorkload, hasValidationErrors, toOptimizePayload, validateWorkloads } from './workload-form'
import { loadWorkloads, saveWorkloads } from './storage'
import type { ModelCatalogueResponse, OptimizeResult, ProviderCatalogue, QualityPreference, StoredReport, TaskType, WorkloadField, WorkloadInput, WorkloadValidation } from './types'

const ResultsDashboard = lazy(() => import('./ResultsDashboard'))

type SaveState = 'saving' | 'saved' | 'unavailable'

const emptyValidation: WorkloadValidation = { fields: {}, formError: '' }

function OptimizerBrand() {
  return (
    <a className="brand-mark" href="/#top" aria-label="TokenWise home">
      <span className="brand-icon" aria-hidden="true"><Icon name="layers" size={19} /></span>
      <span>Token<span className="brand-accent">Wise</span></span>
    </a>
  )
}

function NumericField({
  workload,
  name,
  label,
  placeholder,
  suffix,
  hint,
  error,
  onChange,
}: {
  workload: WorkloadInput
  name: Extract<WorkloadField, 'monthlyRequests' | 'averageInputTokens' | 'averageOutputTokens' | 'repeatedInputPrefixPercent' | 'batchEligibleRequestsPercent'>
  label: string
  placeholder: string
  suffix?: string
  hint?: string
  error?: string
  onChange: (field: WorkloadField, value: string) => void
}) {
  const id = `${workload.id}-${name}`
  const isPercent = name === 'repeatedInputPrefixPercent' || name === 'batchEligibleRequestsPercent'
  return (
    <FormField id={id} label={<>{label}<InferredMarker workload={workload} field={name} /></>} error={error} hint={hint}>
      {({ describedBy, invalid }) => (
        <div className={`input-with-suffix${suffix ? ' has-suffix' : ''}`}>
          <input
            id={id}
            className="form-control"
            type="number"
            min="0"
            max={isPercent ? '100' : undefined}
            step={isPercent ? 'any' : '1'}
            inputMode={isPercent ? 'decimal' : 'numeric'}
            placeholder={placeholder}
            value={workload[name]}
            onChange={(event) => onChange(name, event.target.value)}
            aria-invalid={invalid}
            aria-describedby={describedBy}
          />
          {suffix && <span aria-hidden="true" className="input-suffix">{suffix}</span>}
        </div>
      )}
    </FormField>
  )
}

function InferredMarker({ workload, field }: { workload: WorkloadInput; field: string }) {
  return workload.inferredFields?.includes(field)
    ? <span className="inferred-marker">AI inferred · review</span>
    : null
}

function OptimizerPage() {
  const [workloads, setWorkloads] = useState<WorkloadInput[]>(loadWorkloads)
  const [saveState, setSaveState] = useState<SaveState>('saving')
  const [validation, setValidation] = useState<WorkloadValidation>(emptyValidation)
  const [attemptedSubmit, setAttemptedSubmit] = useState(false)
  const [feedback, setFeedback] = useState('')
  const [catalogue, setCatalogue] = useState<ModelCatalogueResponse | null>(null)
  const [catalogueError, setCatalogueError] = useState('')
  const [result, setResult] = useState<OptimizeResult | null>(null)
  const [savedReport, setSavedReport] = useState<StoredReport | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState('')
  const [description, setDescription] = useState('')
  const [extracting, setExtracting] = useState(false)
  const [intakeMessage, setIntakeMessage] = useState('')
  const [intakeError, setIntakeError] = useState('')

  async function loadCatalogue() {
    setCatalogueError('')
    try {
      setCatalogue(await getModels())
    } catch {
      setCatalogueError('The model catalogue could not be loaded. Check the backend connection and try again.')
    }
  }

  useEffect(() => { void loadCatalogue() }, [])

  useEffect(() => {
    setSaveState(saveWorkloads(workloads) ? 'saved' : 'unavailable')
  }, [workloads])

  function updateWorkload<K extends WorkloadField>(id: string, field: K, value: WorkloadInput[K]) {
    const updated = workloads.map((workload) => workload.id === id
      ? { ...workload, [field]: value, inferredFields: workload.inferredFields?.filter((inferred) => inferred !== field) }
      : workload)
    setWorkloads(updated)
    if (attemptedSubmit) setValidation(validateWorkloads(updated, catalogue?.providers ?? []))
    setFeedback('')
    setSubmitError('')
  }

  async function handleExtract() {
    if (!description.trim()) {
      setIntakeError('Describe one or more workloads first.')
      return
    }
    setExtracting(true)
    setIntakeError('')
    setIntakeMessage('')
    try {
      const response = await postIntake({ description })
      if (response.status === 'manual_fallback' || response.workloads.length === 0) {
        setIntakeMessage(response.message)
        return
      }
      const extracted = response.workloads.map(fromExtractedWorkload)
      setWorkloads((current) => {
        const hasManualInput = current.some((workload) => Object.entries(workload)
          .some(([key, value]) => !['id', 'inferredFields', 'reviewNotes', 'label'].includes(key) && value !== ''))
        return hasManualInput ? [...current, ...extracted] : extracted
      })
      setValidation(emptyValidation)
      setAttemptedSubmit(false)
      setIntakeMessage(response.message)
      setFeedback('Extracted workloads were added to the editable form. Review every marked or blank field.')
    } catch (error) {
      setIntakeError(error instanceof Error ? error.message : 'Extraction failed. Enter workloads manually below.')
    } finally {
      setExtracting(false)
    }
  }

  function addWorkload() {
    const updated = [...workloads, createEmptyWorkload()]
    setWorkloads(updated)
    if (attemptedSubmit) setValidation(validateWorkloads(updated, catalogue?.providers ?? []))
    setFeedback('')
    setSubmitError('')
  }

  function removeWorkload(id: string) {
    if (workloads.length <= 1) return
    const updated = workloads.filter((workload) => workload.id !== id)
    setWorkloads(updated)
    if (attemptedSubmit) setValidation(validateWorkloads(updated, catalogue?.providers ?? []))
    setFeedback('')
    setSubmitError('')
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const result = validateWorkloads(workloads, catalogue?.providers ?? [])
    setAttemptedSubmit(true)
    setValidation(result)
    if (hasValidationErrors(result)) {
      setFeedback('Review the highlighted fields and try again.')
      return
    }
    setSubmitting(true)
    setSubmitError('')
    try {
      const response = await postReport(toOptimizePayload(workloads))
      setSavedReport(response)
      setResult(response.calculated_results)
      window.history.replaceState(null, '', `/report/${response.id}`)
      setFeedback('')
    } catch (error) {
      setSubmitError(error instanceof Error ? error.message : 'Could not save results. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  const saveMessage = saveState === 'saved'
    ? 'Changes are saved on this device.'
    : saveState === 'saving'
      ? 'Saving on this device…'
      : 'Local storage is unavailable in this browser. Keep this page open to retain your entries.'

  return (
    <div className="optimizer-shell">
      <a className="skip-link" href="#optimizer-main">Skip to workload form</a>
      <header className="optimizer-header">
        <div className="container mx-auto optimizer-header-inner">
          <OptimizerBrand />
          <a className="back-link" href="/#top"><Icon name="arrow-left" size={15} /> Back to home</a>
        </div>
      </header>

      <main id="optimizer-main" className="optimizer-main">
        <div className="container mx-auto optimizer-container">
          {!result && <div className="optimizer-intro">
            <p className="section-eyebrow">WORKLOAD INPUT</p>
            <h1>Tell us what you’re building.</h1>
            <p>Describe the LLM workloads you want to explore. Entries are saved in this browser and sent to the TokenWise API only when you calculate results.</p>
            <div className="catalogue-notice" role="note">
              <span className="catalogue-notice-icon"><Icon name="info" size={18} /></span>
              <div>
              <strong>Source-attributed model catalogue</strong>
                <p>Availability, prices and feature eligibility are dated in the registry. Items marked for manual review are not verified for estimation. Routing tiers are provisional engineering judgments, not benchmark scores.</p>
              </div>
            </div>

            {catalogueError && <div className="catalogue-error" role="alert"><p>{catalogueError}</p><button className="text-button" type="button" onClick={() => void loadCatalogue()}>Retry</button></div>}
            {!catalogue && !catalogueError && <p className="catalogue-loading" role="status">Loading source-attributed model catalogue…</p>}
          </div>}

          {result ? <Suspense fallback={<p className="catalogue-loading" role="status">Loading results dashboard…</p>}><ResultsDashboard result={result} report={savedReport ?? undefined} onEdit={() => { setResult(null); setSavedReport(null); setSubmitError(''); window.history.pushState(null, '', '/optimizer') }} /></Suspense> : <form className="workload-form" noValidate aria-busy={submitting} onSubmit={handleSubmit}>
            <div className="form-topline">
              <div><h2>Your workloads</h2><p>Add one entry for each distinct use case.</p></div>
              <p className={`save-indicator save-${saveState}`} role="status"><span />{saveMessage}</p>
            </div>

            <section className="intake-panel" aria-labelledby="intake-heading">
              <div><p className="section-eyebrow">PLAIN-ENGLISH INTAKE</p><h3 id="intake-heading">Describe your workloads</h3><p>AI can draft multiple entries. Review every extracted value before calculating.</p></div>
              <label htmlFor="workload-description" className="sr-only">Workload description</label>
              <textarea
                id="workload-description"
                className="form-control intake-textarea"
                maxLength={12_000}
                rows={4}
                value={description}
                onChange={(event) => { setDescription(event.target.value); setIntakeError(''); setIntakeMessage('') }}
                placeholder="Example: We handle about 20,000 support chats per month. Each request is around 1,200 input and 300 output tokens. We use OpenAI GPT-6 Luna and need good-enough quality."
                aria-describedby="intake-description-help"
              />
              <div className="intake-actions">
                <p id="intake-description-help">Up to 12,000 characters. The description is sent to the backend only when you extract.</p>
                <button className="button button-primary" type="button" onClick={() => void handleExtract()} disabled={extracting || !description.trim()}>
                  {extracting ? 'Extracting…' : 'Extract Workloads'} <Icon name="arrow-right" size={16} />
                </button>
              </div>
              {extracting && <p className="intake-status" role="status">Extracting workload details. You can continue with manual entry if extraction is unavailable.</p>}
              {intakeError && <p className="form-error" role="alert">{intakeError} Manual entry is still available below.</p>}
              {intakeMessage && <p className="intake-status" role="status">{intakeMessage}</p>}
            </section>

            {validation.formError && <p className="form-error" role="alert">{validation.formError}</p>}
            {submitError && <p className="form-error" role="alert">{submitError}</p>}

            <div className="workload-list">
              {workloads.map((workload, index) => {
                const errors = validation.fields[workload.id] ?? {}
                const provider: ProviderCatalogue | undefined = catalogue?.providers.find((item) => item.id === workload.provider)
                return (
                  <fieldset className="workload-card" key={workload.id}>
                      <legend className="sr-only">Workload {index + 1}{workload.label ? `: ${workload.label}` : ''}</legend>
                    <div className="workload-card-heading">
                      <div className="workload-title"><span className="workload-index">{String(index + 1).padStart(2, '0')}</span><h3>{workload.label ? `${workload.label} · Workload ${index + 1}` : `Workload ${index + 1}`}</h3></div>
                      <button
                        className="remove-workload"
                        type="button"
                        onClick={() => removeWorkload(workload.id)}
                        disabled={workloads.length === 1}
                        aria-label={`Remove workload ${index + 1}`}
                        title={workloads.length === 1 ? 'At least one workload is required' : undefined}
                      >
                        <Icon name="trash" size={16} /> Remove
                      </button>
                    </div>

                    <div className="workload-grid">
                      <FormField id={`${workload.id}-provider`} label={<>Provider<InferredMarker workload={workload} field="provider" /></>} error={errors.provider}>
                        {({ describedBy, invalid }) => (
                          <select
                            id={`${workload.id}-provider`}
                            className="form-control"
                            value={workload.provider}
                            onChange={(event) => {
                              const updated = workloads.map((item) => item.id === workload.id
                                ? { ...item, provider: event.target.value as WorkloadInput['provider'], model: '', inferredFields: item.inferredFields?.filter((field) => field !== 'provider' && field !== 'model') }
                                : item)
                              setWorkloads(updated)
                              if (attemptedSubmit) setValidation(validateWorkloads(updated, catalogue?.providers ?? []))
                              setFeedback('')
                              setSubmitError('')
                            }}
                            aria-invalid={invalid}
                            aria-describedby={describedBy}
                          >
                            <option value="">Select a provider</option>
                            {providers.map((id) => {
                              const item = catalogue?.providers.find((entry) => entry.id === id)
                              return <option key={id} value={id}>{item?.name ?? id}</option>
                            })}
                          </select>
                        )}
                      </FormField>

                      <FormField id={`${workload.id}-model`} label={<>Model<InferredMarker workload={workload} field="model" /></>} error={errors.model} hint={provider ? 'Model tiers and task routing are provisional engineering judgments, not benchmark results.' : undefined}>
                        {({ describedBy, invalid }) => (
                          <select
                            id={`${workload.id}-model`}
                            className="form-control"
                            value={workload.model}
                            disabled={!provider || !catalogue}
                            onChange={(event) => updateWorkload(workload.id, 'model', event.target.value)}
                            aria-invalid={invalid}
                            aria-describedby={describedBy}
                          >
                            <option value="">{provider ? 'Select a model' : 'Choose a provider first'}</option>
                            {(['flagship', 'mid_tier', 'smallest'] as const).map((tier) => (
                              <optgroup key={tier} label={modelTierLabels[tier]}>
                                {provider?.models.filter((model) => model.tier === tier).map((model) => (
                                  <option key={model.id} value={model.id} disabled={model.availability === 'unavailable'}>{model.name}{model.availability === 'manual_review' ? ' · review needed' : model.availability === 'unavailable' ? ' · retired' : ''}</option>
                                ))}
                              </optgroup>
                            ))}
                          </select>
                        )}
                      </FormField>

                      {provider?.models.find((model) => model.id === workload.model) && (() => {
                        const selected = provider.models.find((model) => model.id === workload.model)!
                        const pricing = selected.pricing
                        return <div className="model-evidence" role="note">
                          <strong>{pricing.status === 'verified' ? 'Published pricing' : 'Pricing needs manual review'}</strong>
                          {pricing.status === 'verified' && pricing.input_usd_per_million !== null && pricing.output_usd_per_million !== null
                            ? <p>Input ${pricing.input_usd_per_million} / output ${pricing.output_usd_per_million} per 1M tokens. Conditional rates may apply.</p>
                            : <p>Numeric pricing is unavailable or conditional; this model is not ready for an estimate.</p>}
                          <a href={pricing.source_url} target="_blank" rel="noreferrer">Pricing source</a>
                        </div>
                      })()}

                      <NumericField workload={workload} name="monthlyRequests" label="Monthly requests" placeholder="e.g. 25000" hint="Whole requests per month." error={errors.monthlyRequests} onChange={(field, value) => updateWorkload(workload.id, field, value)} />
                      <NumericField workload={workload} name="averageInputTokens" label="Avg. input tokens / request" placeholder="e.g. 1200" hint="Whole tokens per request." error={errors.averageInputTokens} onChange={(field, value) => updateWorkload(workload.id, field, value)} />
                      <NumericField workload={workload} name="averageOutputTokens" label="Avg. output tokens / request" placeholder="e.g. 400" hint="Whole tokens per request." error={errors.averageOutputTokens} onChange={(field, value) => updateWorkload(workload.id, field, value)} />

                      <FormField id={`${workload.id}-taskType`} label={<>Task type<InferredMarker workload={workload} field="taskType" /></>} error={errors.taskType}>
                        {({ describedBy, invalid }) => (
                          <select id={`${workload.id}-taskType`} className="form-control" value={workload.taskType} onChange={(event) => updateWorkload(workload.id, 'taskType', event.target.value as TaskType | '')} aria-invalid={invalid} aria-describedby={describedBy}>
                            <option value="">Choose a task type</option>
                            {taskTypes.map((task) => <option key={task.value} value={task.value}>{task.label}</option>)}
                          </select>
                        )}
                      </FormField>

                      <FormField id={`${workload.id}-qualityPreference`} label={<>Quality preference<InferredMarker workload={workload} field="qualityPreference" /></>} error={errors.qualityPreference}>
                        {({ describedBy, invalid }) => (
                          <select id={`${workload.id}-qualityPreference`} className="form-control" value={workload.qualityPreference} onChange={(event) => updateWorkload(workload.id, 'qualityPreference', event.target.value as QualityPreference | '')} aria-invalid={invalid} aria-describedby={describedBy}>
                            <option value="">Choose a preference</option>
                            {qualityPreferences.map((quality) => <option key={quality.value} value={quality.value}>{quality.label}</option>)}
                          </select>
                        )}
                      </FormField>

                      <NumericField workload={workload} name="repeatedInputPrefixPercent" label="Repeated input prefix" placeholder="e.g. 30" suffix="%" hint="Share of input tokens repeated across requests." error={errors.repeatedInputPrefixPercent} onChange={(field, value) => updateWorkload(workload.id, field, value)} />
                      <NumericField workload={workload} name="batchEligibleRequestsPercent" label="Batch-eligible requests" placeholder="e.g. 20" suffix="%" hint="Share of requests that could wait for batch processing." error={errors.batchEligibleRequestsPercent} onChange={(field, value) => updateWorkload(workload.id, field, value)} />
                    </div>
                    {workload.reviewNotes?.map((note) => <p className="intake-review-note" role="note" key={note}>{note}</p>)}
                  </fieldset>
                )
              })}
            </div>

            <div className="form-actions">
              <button className="add-workload" type="button" onClick={addWorkload}><Icon name="plus" size={17} /> Add another workload</button>
              <button className="button button-primary" type="submit" disabled={submitting || !catalogue}>
                {submitting ? 'Calculating…' : 'Calculate results'} <Icon name="arrow-right" size={17} />
              </button>
            </div>
            {submitting && <p className="catalogue-loading" role="status">Calculating workload results…</p>}
            <p className="form-feedback" role="status" aria-live="polite">{feedback}</p>
            <p className="form-disclaimer">Calculations use backend registry data. Models without verified prices or task quality evidence are excluded or flagged for review. No provider accounts are connected.</p>
          </form>}
        </div>
      </main>
      <footer className="optimizer-footer">
        <div className="container mx-auto"><span>TokenWise</span><span>Workload setup · Preview</span></div>
      </footer>
    </div>
  )
}

export default OptimizerPage
