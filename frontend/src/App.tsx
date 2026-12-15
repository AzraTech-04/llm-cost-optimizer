import ButtonLink from './components/ButtonLink'
import Icon, { type IconName } from './components/Icon'
import SectionHeading from './components/SectionHeading'
import OptimizerPage from './features/optimizer/OptimizerPage'
import SavedReportPage from './features/optimizer/SavedReportPage'
import { getReportId, resolveRoutePath } from './routes'

const providers = ['OpenAI', 'Anthropic', 'Google (Gemini)', 'Mistral', 'DeepSeek', 'Groq (Llama hosting)']

const benefits: { icon: IconName; title: string; description: string }[] = [
  { icon: 'compass', title: 'See the whole picture', description: 'Bring model usage into one clear view, so teams know what to look at next.' },
  { icon: 'scale', title: 'Choose with context', description: 'Give product and engineering teams a shared way to think about model tradeoffs.' },
  { icon: 'spark', title: 'Build with confidence', description: 'Make room for experimentation while keeping cost awareness in the conversation.' },
]

const workflow = [
  { number: '01', title: 'Bring your usage', description: 'Start with the model and token usage your team wants to understand.' },
  { number: '02', title: 'Explore your options', description: 'Review model choices and the tradeoffs that matter for your workload.' },
  { number: '03', title: 'Build what’s next', description: 'Use a clearer view of costs to guide your next product decision.' },
]

const questions = [
  {
    question: 'What is TokenWise?',
    answer: 'TokenWise helps teams estimate LLM spend from workload inputs and source-attributed model pricing. Estimates flag missing price or quality evidence for review.',
  },
  {
    question: 'Which providers can I connect today?',
    answer: 'The catalogue currently covers OpenAI, Anthropic, Google Gemini, Mistral, DeepSeek, and Groq-hosted Llama models. TokenWise does not connect provider accounts.',
  },
  {
    question: 'Can I calculate savings now?',
    answer: 'Yes. Enter monthly workload volume to get a deterministic estimate from registry prices. Model routing is offered only when task quality evidence is verified; some savings scenarios are explicitly assumptions.',
  },
  {
    question: 'Do I need to change my model provider?',
    answer: 'The product direction is to help teams compare choices within their existing workflows. No provider switching or account connection is available in this preview.',
  },
]

function Brand() {
  return (
    <a className="brand-mark" href="/#top" aria-label="TokenWise home">
      <span className="brand-icon" aria-hidden="true"><Icon name="layers" size={19} /></span>
      <span>Token<span className="brand-accent">Wise</span></span>
    </a>
  )
}

function Header() {
  return (
    <header className="site-header">
      <div className="container mx-auto header-inner">
        <Brand />
        <nav className="main-nav" aria-label="Main navigation">
          <a href="#how-it-works">How It Works</a>
          <a href="#faq">FAQ</a>
        </nav>
        <ButtonLink href="/optimizer" variant="small">
          Optimize Now <Icon name="arrow-up-right" size={15} />
        </ButtonLink>
      </div>
    </header>
  )
}

function WorkspacePreview() {
  return (
    <div className="workspace" role="group" aria-label="Illustrative TokenWise workspace preview">
      <div className="workspace-topbar">
        <div className="window-dots" aria-hidden="true"><i /><i /><i /></div>
        <span className="preview-label">WORKSPACE PREVIEW</span>
        <span className="preview-live"><span /> Preview</span>
      </div>
      <div className="workspace-content">
        <div className="workspace-heading">
          <div><p className="workspace-kicker">OVERVIEW</p><h2>Your AI spend, in focus.</h2></div>
          <span className="workspace-avatar" aria-hidden="true">T</span>
        </div>
        <div className="preview-note">
          <span className="preview-note-icon"><Icon name="spark" size={16} /></span>
          <span>Understand usage before the next big launch.</span>
        </div>
        <div className="chart-card" aria-hidden="true">
          <div className="chart-header"><span>Usage overview</span><span className="chart-period">Preview</span></div>
          <div className="chart-area">
            <div className="chart-lines"><i /><i /><i /></div>
            <div className="chart-bars">
              {[36, 52, 43, 68, 55, 78, 61, 88, 69, 94, 74, 82].map((height, index) => (
                <span key={index} style={{ height: `${height}%` }} />
              ))}
            </div>
          </div>
          <div className="chart-axis"><span>Usage data will appear here</span><span>Illustration</span></div>
        </div>
        <div className="workspace-footnote"><Icon name="lock" size={13} /> No account connection in this preview</div>
      </div>
      <span className="workspace-glow" aria-hidden="true" />
    </div>
  )
}

function Providers() {
  return (
    <section className="provider-section" aria-labelledby="providers-title">
      <div className="container mx-auto provider-inner">
        <p id="providers-title">PLANNED PROVIDER COVERAGE</p>
        <div className="provider-list" aria-label="Providers planned for future coverage">
          {providers.map((provider) => <span key={provider}>{provider}</span>)}
        </div>
        <p className="provider-note">Provider integrations are not live yet.</p>
      </div>
    </section>
  )
}

function LandingPage() {
  return (
    <div id="top" className="app-shell">
      <a className="skip-link" href="#main">Skip to content</a>
      <Header />
      <main id="main">
        <section className="hero-section">
          <div className="container mx-auto hero-grid">
            <div className="hero-copy">
              <p className="eyebrow"><span className="eyebrow-dot" /> A clearer way to think about AI spend</p>
              <h1>Spend less on LLMs.<br /><span>Build more.</span></h1>
              <p className="hero-description">Make model costs easier to understand, so your team can focus on building what matters.</p>
              <div className="hero-actions">
                <ButtonLink href="/optimizer">Calculate My Savings <Icon name="arrow-right" size={17} /></ButtonLink>
                <a className="text-link" href="#how-it-works">See how it works <Icon name="arrow-down" size={15} /></a>
              </div>
              <p className="hero-footnote">Cost estimate preview · Review source and assumption notes</p>
            </div>
            <div className="hero-visual"><WorkspacePreview /></div>
          </div>
          <div className="hero-bottom-line" aria-hidden="true" />
        </section>

        <Providers />

        <section id="benefits" className="section benefits-section">
          <div className="container mx-auto">
            <SectionHeading
              eyebrow="WHY TOKENWISE"
              title={<>Clarity for the way<br className="desktop-break" /> you build with AI.</>}
              description="A thoughtful foundation for making model usage and cost part of better product decisions."
            />
            <div className="benefit-grid">
              {benefits.map((benefit) => (
                <article className="benefit-card" key={benefit.title}>
                  <span className="benefit-icon"><Icon name={benefit.icon} size={21} /></span>
                  <h3>{benefit.title}</h3><p>{benefit.description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section id="how-it-works" className="section workflow-section">
          <div className="container mx-auto workflow-layout">
            <div className="workflow-intro">
              <SectionHeading
                eyebrow="HOW IT WORKS"
                title={<>Three steps to<br />a clearer picture.</>}
                description="The intended TokenWise workflow, as the product takes shape."
                align="left"
              />
              <span className="coming-soon"><span /> Product workflow in development</span>
            </div>
            <div className="workflow-list">
              {workflow.map((step) => (
                <article className="workflow-step" key={step.number}>
                  <span className="step-number">{step.number}</span>
                  <div><h3>{step.title}</h3><p>{step.description}</p></div>
                  <Icon name="arrow-up-right" size={17} className="step-arrow" />
                </article>
              ))}
            </div>
          </div>
        </section>

        <section id="faq" className="section faq-section">
          <div className="container mx-auto faq-layout">
            <SectionHeading
              eyebrow="GOOD TO KNOW"
              title={<>A few things<br />you might ask.</>}
              description="A clear picture of what this preview is—and what’s still to come."
              align="left"
            />
            <div className="faq-list">
              {questions.map(({ question, answer }) => (
                <details className="faq-item" key={question}>
                  <summary>{question}<span className="faq-toggle" aria-hidden="true" /></summary>
                  <p>{answer}</p>
                </details>
              ))}
            </div>
          </div>
        </section>

        <section className="closing-section">
          <div className="container mx-auto closing-inner">
            <div>
              <p className="eyebrow eyebrow-light"><span className="eyebrow-dot" /> A smarter starting point</p>
              <h2>Build more. Spend thoughtfully.</h2>
              <p>TokenWise is taking shape. Explore the workflow we’re building toward.</p>
            </div>
            <ButtonLink href="#how-it-works" variant="light">Explore the workflow <Icon name="arrow-up-right" size={16} /></ButtonLink>
          </div>
        </section>
      </main>
      <footer className="site-footer">
        <div className="container mx-auto footer-inner">
          <Brand />
          <p>Thoughtful AI spend starts with clarity.</p>
          <a href="#top" className="back-to-top">Back to top <Icon name="arrow-up" size={14} /></a>
          <span className="footer-copyright">© {new Date().getFullYear()} TokenWise</span>
        </div>
      </footer>
    </div>
  )
}

function App() {
  const pathname = typeof window === 'undefined' ? '/' : window.location.pathname
  const currentPath = resolveRoutePath(pathname)
  if (currentPath === '/optimizer') return <OptimizerPage />
  if (currentPath === '/report') {
    const reportId = getReportId(pathname)
    return reportId ? <SavedReportPage reportId={reportId} /> : <LandingPage />
  }
  return <LandingPage />
}

export default App
