const ORDER = [
  'extracting_reference',
  'extracting_rehearsal',
  'uploading',
  'queued',
  'running',
  'completed'
]

export default function ProcessingScreen({
  stage, progress, text, onCancel, steps = ORDER
}) {
  const current = steps.indexOf(stage)

  return (
    <div className="card processing" aria-busy="true">

      <h2>{text.processingTitle}</h2>

      <div className="loading-status" role="status">
        <span className="spinner" aria-hidden="true" />
        <span>{text.stages[stage] || text.pleaseWait}</span>
      </div>

      {['extracting_reference', 'extracting_rehearsal', 'uploading'].includes(stage) && (
        <p className="notice" role="note">
          {text.keepScreenOpen}
        </p>
      )}

      {progress != null && (
        <progress
          className="progress-bar"
          value={progress}
          max={1}
          aria-label={text.processingTitle}
        />
      )}

      <ol className="steps">
        {steps.map((s, i) => (
          <li
            key={s}
            className={
              i < current ? 'done' :
              i === current ? 'active' : ''
            }
          >
            {text.stages[s]}
            {i === current && progress != null
              ? ` · ${Math.round(progress * 100)}%`
              : ''}
          </li>
        ))}
      </ol>

      <button
        type="button"
        className="btn secondary"
        onClick={onCancel}
      >
        {text.cancel}
      </button>
    </div>
  )
}