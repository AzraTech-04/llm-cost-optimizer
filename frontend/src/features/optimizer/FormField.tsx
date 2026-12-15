import type { ReactNode } from 'react'

interface FormFieldProps {
  id: string
  label: ReactNode
  error?: string
  hint?: string
  children: (accessibility: { describedBy?: string; invalid: boolean }) => ReactNode
}

function FormField({ id, label, error, hint, children }: FormFieldProps) {
  const hintId = hint ? `${id}-hint` : undefined
  const errorId = error ? `${id}-error` : undefined
  const describedBy = [hintId, errorId].filter(Boolean).join(' ') || undefined

  return (
    <div className="workload-field">
      <label htmlFor={id}>{label}</label>
      {children({ describedBy, invalid: Boolean(error) })}
      {hint && <p id={hintId} className="field-hint">{hint}</p>}
      {error && <p id={errorId} className="field-error" role="alert">{error}</p>}
    </div>
  )
}

export default FormField
