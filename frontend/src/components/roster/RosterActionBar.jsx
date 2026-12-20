export default function RosterActionBar({
  roster,
  validation,
  onValidate,
  onPublish,
}) {
  if (!roster) return null

  const published = roster.status === 'Published'

  return (
    <footer className="roster-action-bar">
      <div className="action-bar-info">
        <strong>
          Version {roster.version} · {roster.status}
        </strong>

        <span className={`action-bar-gaps ${validation.gaps > 0 ? 'has-gaps' : 'no-gaps'}`}>
          {validation.gaps} Coverage Gaps
        </span>
      </div>

      <div className="action-bar-buttons">
        <button
          className="secondary-action"
          onClick={onValidate}
          disabled={published}
        >
          Validate Roster
        </button>

        <button
          className="publish-action"
          onClick={onPublish}
          disabled={!validation.valid || published}
          title={!validation.valid ? 'Validate the roster successfully before publishing.' : ''}
        >
          <span className="material-symbols-outlined">publish</span>
          {published ? 'Published' : 'Publish'}
        </button>
      </div>
    </footer>
  )
}