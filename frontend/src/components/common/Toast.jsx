import { useEffect } from 'react'

export default function Toast({ toast, onDismiss }) {
  useEffect(() => {
    if (!toast) return

    const timer = setTimeout(onDismiss, 4000)

    return () => clearTimeout(timer)
  }, [toast, onDismiss])

  if (!toast) return null

  return (
    <div
      className={`app-toast toast-${toast.type}`}
      role={toast.type === 'error' ? 'alert' : 'status'}
    >
      <span className="material-symbols-outlined toast-icon">
        {toast.type === 'success' && 'check_circle'}
        {toast.type === 'warning' && 'warning'}
        {toast.type === 'error' && 'error'}
      </span>

      <span className="toast-message">{toast.message}</span>

      <button
        className="toast-dismiss"
        onClick={onDismiss}
        aria-label="Dismiss notification"
      >
        ×
      </button>
    </div>
  )
}