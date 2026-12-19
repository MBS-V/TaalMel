import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { createClient } from './api/index.js'
import { loadSamplePoses } from './api/mock.js'
import AdaptScreen from './components/AdaptScreen.jsx'
import LanguageSelect from './components/LanguageSelect.jsx'
import PracticeScreen from './components/PracticeScreen.jsx'
import ProcessingScreen from './components/ProcessingScreen.jsx'
import ResultsScreen from './components/ResultsScreen.jsx'
import UploadScreen from './components/UploadScreen.jsx'
import { t } from './i18n.js'
import { extractPosesFromFile } from './lib/extractPoses.js'

export default function App({ client: injectedClient }) {
  const client = useMemo(() => injectedClient || createClient(), [injectedClient])
  const [lang, setLang] = useState('en')
  const text = t(lang)
  const [screen, setScreen] = useState('upload')
  const [stage, setStage] = useState(null)
  const [steps, setSteps] = useState(undefined)
  const [progress, setProgress] = useState(null)
  const [error, setError] = useState(null)
  const [uploadError, setUploadError] = useState(null)
  const [uploadKey, setUploadKey] = useState(0)
  const [busy, setBusy] = useState(false)
  const [busyMessage, setBusyMessage] = useState(null)
  const [run, setRun] = useState(null) // { jobId, result, poses, videos, isSample, timing }
  const [coaching, setCoaching] = useState(null)
  const [adaptation, setAdaptation] = useState(null)
  const [decision, setDecision] = useState(null)
  const [practiceResult, setPracticeResult] = useState(null)
  const abortRef = useRef(null)
  const actionRef = useRef(null)
  const [coachingFailed, setCoachingFailed] = useState(false)

  useEffect(() => { document.documentElement.lang = lang }, [lang])
  // Make error messages visible when an action fails.
  useEffect(() => {
    if (error) {
      document.querySelector('.error-banner')?.scrollIntoView?.({
        behavior: 'smooth',
        block: 'center',
      })
    }
  }, [error])

  // Coaching follows the chosen language.
  useEffect(() => {
    if (!run) return
    let alive = true
    setCoaching(null)
    setCoachingFailed(false)
    client.coaching(run.jobId, lang).then((c) => alive && setCoaching(c)).catch((e) => { if (alive) { setCoachingFailed(true); setError(e) } })
    return () => { alive = false }
  }, [run, lang, client])

  const fail = (e, signal) => {
    if (signal.aborted) return
    if (e?.name === 'AbortError') return setScreen('upload')
    setError(e)
    setScreen((s) => (s === 'processing' ? 'upload' : s))
  }

  const begin = () => {
    if (abortRef.current && !abortRef.current.signal.aborted) return null
    abortRef.current = new AbortController()
    setError(null)
    setUploadError(null)
    setProgress(null)
    setScreen('processing')
    return abortRef.current.signal
  }

  const startSample = useCallback(async (name) => {
    const signal = begin()
    if (!signal) return
    setSteps(['queued', 'running', 'completed'])
    try {
      setStage('queued')
      const poses = await loadSamplePoses(name)
      if (signal.aborted) return
      const { jobId, result } = await client.runAnalysis({ sample: name }, { onStage: (s) => { if (!signal.aborted) setStage(s) }, signal })
      if (signal.aborted) return
      setRun({ jobId, result, poses, videos: null, isSample: true })
      setAdaptation(null)
      setPracticeResult(null)
      setScreen('results')
    } catch (e) { fail(e, signal) } finally {
      if (abortRef.current?.signal === signal) abortRef.current = null
    }
  }, [client])

  const startAnalyse = useCallback(async ({ files, timing, useMusic }) => {
    const signal = begin()
    if (!signal) return
    setSteps(undefined)
    let activeFile = 'reference'
    try {
      setStage('extracting_reference')
      const reference = await extractPosesFromFile(files.reference, { onProgress: (p) => { if (!signal.aborted) setProgress(p) }, signal })
      if (signal.aborted) return
      setProgress(null)
      activeFile = 'rehearsal'
      setStage('extracting_rehearsal')
      const rehearsal = await extractPosesFromFile(files.rehearsal, { onProgress: (p) => { if (!signal.aborted) setProgress(p) }, signal })
      if (signal.aborted) return
      setProgress(null)
      activeFile = null
      const inputs = {
        referencePose: reference, rehearsalPose: rehearsal,
        referenceVideo: useMusic ? files.reference : undefined, rehearsalVideo: useMusic ? files.rehearsal : undefined
      }
      const { jobId, result } = await client.runAnalysis({ inputs, timing }, { onStage: (s) => { if (!signal.aborted) setStage(s) }, signal })
      if (signal.aborted) return
      const videos = { reference: URL.createObjectURL(files.reference), rehearsal: URL.createObjectURL(files.rehearsal) }
      setRun({ jobId, result, poses: { reference, rehearsal }, videos, isSample: false, timing, useMusic })
      setAdaptation(null)
      setPracticeResult(null)
      setScreen('results')
    } catch (e) {
      if (!signal.aborted && activeFile &&
          ['video_too_long', 'video_unreadable'].includes(e.code)) {
        setUploadError({ field: activeFile, code: e.code })
        setScreen('upload')
      } else {
        fail(e, signal)
      }
    } finally {
      if (abortRef.current?.signal === signal) abortRef.current = null
    }
  }, [client])

  const beginAction = () => {
    if (actionRef.current) return null
    const controller = new AbortController()
    actionRef.current = controller
    return controller
  }

  const finishAction = (controller) => {
    if (actionRef.current !== controller) return
    actionRef.current = null
    setBusy(false)
    setBusyMessage(null)
    setProgress(null)
  }

  const flag = async (start, end) => {
    const controller = beginAction()
    if (!controller) return
    const signal = controller.signal
    setBusy(true)
    setBusyMessage('findingMove')
    setError(null)
    try {
      const a = await client.adapt(run.jobId, start, end, lang)
      if (signal.aborted) return
      setAdaptation(a)
      setDecision(a.status || 'proposed')
      setPracticeResult(null)
      setScreen('adapt')
    } catch (e) { if (!signal.aborted) setError(e) } finally { finishAction(controller) }
  }

  const decide = async (d) => {
    const controller = beginAction()
    if (!controller) return
    const signal = controller.signal
    setBusy(true)
    setError(null)
    setBusyMessage('savingDecision')
    try {
      const r = await client.decide(adaptation.adaptation_id, d)
      if (signal.aborted) return
      setDecision(r.status)
    } catch (e) { if (!signal.aborted) setError(e) } finally { finishAction(controller) }
  }

  const practise = async ({ sample, file }) => {
    const controller = beginAction()
    if (!controller) return
    const signal = controller.signal
    setBusy(true)
    setBusyMessage('processingPractice')
    setProgress(null)
    setError(null)
    try {
      let args = { adaptationId: adaptation.adaptation_id, sample: Boolean(sample) }
      if (file) {
        const rehearsalPose = await extractPosesFromFile(file, { onProgress: (p) => { if (!signal.aborted) setProgress(p) }, signal })
        if (signal.aborted) return
        setProgress(null)
        args = { ...args, inputs: { rehearsalPose, rehearsalVideo: run.useMusic ? file : undefined }, timing: run.timing }
      }
      const { result } = await client.runPractice(args, { onStage: (s) => { if (!signal.aborted) setStage(s) }, signal })
      if (signal.aborted) return
      setPracticeResult(result)
    } catch (e) { if (!signal.aborted) setError(e) } finally { finishAction(controller) }
  }

  const cancelAnalysis = () => {
    abortRef.current?.abort()
    abortRef.current = null
    setProgress(null)
    setError(null)
    setUploadError(null)
    setScreen('upload')
  }

  const reset = () => {
    setUploadKey((k) => k + 1)
    setUploadError(null)
    abortRef.current?.abort()
    abortRef.current = null
    actionRef.current?.abort()
    actionRef.current = null
    setBusy(false)
    setBusyMessage(null)
    setProgress(null)
    setCoaching(null)
    setCoachingFailed(false)
    setDecision(null)
    if (run?.videos) Object.values(run.videos).forEach((u) => URL.revokeObjectURL(u))
    setRun(null)
    setAdaptation(null)
    setPracticeResult(null)
    setError(null)
    setScreen('upload')
  }

  const isSample = run?.isSample || run?.result?.source?.is_sample_data
  const errorText = error ? (text.errors[error.code] || error.message || text.errors.generic) : null

  return (
    <div className="app">
      <header className="site-header">
        <div className="brand">
          <span className="logo" aria-hidden="true" />
          <div>
            <h1>TaalMel</h1>
            <p className="tagline">{text.tagline}</p>
          </div>
        </div>
        <div className="header-actions">
          <LanguageSelect value={lang} onChange={setLang} label={text.language} />
          {screen !== 'upload' && <button type="button" className="btn ghost" onClick={reset}>{text.startOver}</button>}
        </div>
      </header>

      <main>
        {isSample && screen !== 'upload' && screen !== 'processing' && (
          <p className="sample-banner" role="note">{client.mode === 'mock' ? text.sampleBanner : text.sampleBannerApi}</p>
        )}
        {errorText && <p className="error-banner" role="alert">{errorText}</p>}
        {busy && busyMessage && (
          <div className="loading-status" role="status">
            <span className="spinner" aria-hidden="true" />
            <span>{text[busyMessage]}</span>
            {busyMessage === 'processingPractice' &&
              progress != null && (
                <span>{Math.round(progress * 100)}%</span>
              )}
          </div>
        )}

        {(screen === 'upload' || screen === 'processing') && (
          <div hidden={screen !== 'upload'}>
            <UploadScreen key={uploadKey} text={text}
              mode={client.mode} onAnalyse={startAnalyse}
              onSample={startSample} uploadError={uploadError}
              onClearUploadError={(field) => setUploadError(
                (e) => e?.field === field ? null : e
              )} />
          </div>
        )}
        {screen === 'processing' && (
          <ProcessingScreen stage={stage} progress={progress} text={text} onCancel={cancelAnalysis}
            steps={steps} />
        )}
        {screen === 'results' && run && (
          <ResultsScreen result={run.result} coaching={coaching} coachingFailed={coachingFailed} poses={run.poses} videos={run.videos} text={text} onFlag={flag} busy={busy} />
        )}
        {screen === 'adapt' && adaptation && (
          <AdaptScreen adaptation={adaptation} lang={lang} text={text} decision={decision} busy={busy}
            onDecision={decide} onPractice={() => setScreen('practice')} onBack={() => { if (!actionRef.current) setScreen('results') }} />
        )}
        {screen === 'practice' && adaptation && (
          <PracticeScreen mode={client.mode} isSample={isSample} text={text} onRun={practise} busy={busy}
            practiceResult={practiceResult} originalResult={run.result} adaptation={adaptation} onBack={() => { if (!actionRef.current) setScreen('adapt') }} />
        )}
      </main>

      <footer className="site-footer"><p>{text.privacy}</p></footer>
    </div>
  )
}
