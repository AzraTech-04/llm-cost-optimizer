import { useEffect, useState } from 'react'
import { getHealth, type HealthStatus } from './lib/api'

function App() {
  const [health, setHealth] = useState<HealthStatus | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getHealth().then(setHealth).catch(() => setError('Backend is unavailable'))
  }, [])

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col justify-center px-6 py-16">
      <p className="text-sm font-semibold uppercase tracking-[0.2em] text-cyan-400">Starter project</p>
      <h1 className="mt-4 text-4xl font-bold tracking-tight text-white sm:text-5xl">LLM Cost Optimizer</h1>
      <p className="mt-5 max-w-xl text-lg leading-8 text-slate-300">
        A foundation for understanding and managing language model costs.
      </p>
      <div className="mt-10 inline-flex w-fit items-center gap-3 rounded-lg border border-slate-700 bg-slate-800/70 px-4 py-3 text-sm text-slate-200">
        <span className={`h-2.5 w-2.5 rounded-full ${health ? 'bg-emerald-400' : error ? 'bg-rose-400' : 'animate-pulse bg-amber-300'}`} />
        {health ? `Backend: ${health.status}` : error ?? 'Checking backend…'}
      </div>
    </main>
  )
}

export default App
