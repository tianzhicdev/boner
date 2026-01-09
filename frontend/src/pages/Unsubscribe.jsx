import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'

const styles = {
  container: {
    minHeight: '100vh',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    padding: '2rem',
  },
  card: {
    backgroundColor: 'white',
    borderRadius: '1rem',
    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
    padding: '2.5rem',
    width: '100%',
    maxWidth: '450px',
    textAlign: 'center',
  },
  title: {
    fontSize: '1.5rem',
    fontWeight: '700',
    color: '#1f2937',
    marginBottom: '1rem',
  },
  text: {
    color: '#6b7280',
    marginBottom: '1.5rem',
    lineHeight: '1.6',
  },
  button: {
    padding: '0.875rem 2rem',
    backgroundColor: '#dc2626',
    color: 'white',
    border: 'none',
    borderRadius: '0.5rem',
    fontSize: '1rem',
    fontWeight: '600',
    cursor: 'pointer',
    transition: 'background-color 0.2s',
    marginBottom: '1rem',
  },
  buttonDisabled: {
    backgroundColor: '#9ca3af',
    cursor: 'not-allowed',
  },
  cancelLink: {
    display: 'block',
    color: '#6b7280',
    fontSize: '0.875rem',
  },
  successIcon: {
    width: '64px',
    height: '64px',
    backgroundColor: '#ecfdf5',
    borderRadius: '50%',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    margin: '0 auto 1.5rem',
  },
  errorIcon: {
    width: '64px',
    height: '64px',
    backgroundColor: '#fef2f2',
    borderRadius: '50%',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    margin: '0 auto 1.5rem',
  },
  homeLink: {
    display: 'inline-block',
    marginTop: '1.5rem',
    color: '#3b82f6',
    fontWeight: '500',
  },
}

export default function Unsubscribe() {
  const { id } = useParams()
  const [status, setStatus] = useState('confirm') // confirm, loading, success, error
  const [subscription, setSubscription] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    // Fetch subscription details to show what they're unsubscribing from
    fetch(`/api/subscriptions/${id}`)
      .then((res) => {
        if (!res.ok) throw new Error('Subscription not found')
        return res.json()
      })
      .then((data) => setSubscription(data))
      .catch(() => {
        // Subscription might already be deleted, that's ok
      })
  }, [id])

  const handleUnsubscribe = async () => {
    setStatus('loading')

    try {
      const response = await fetch(`/api/subscriptions/${id}`, {
        method: 'DELETE',
      })

      if (!response.ok) {
        const data = await response.json()
        throw new Error(data.error || 'Failed to unsubscribe')
      }

      setStatus('success')
    } catch (err) {
      setError(err.message)
      setStatus('error')
    }
  }

  if (status === 'success') {
    return (
      <div style={styles.container}>
        <div style={styles.card}>
          <div style={styles.successIcon}>
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#059669" strokeWidth="2">
              <polyline points="20,6 9,17 4,12"></polyline>
            </svg>
          </div>
          <h1 style={styles.title}>Unsubscribed</h1>
          <p style={styles.text}>
            You have been successfully unsubscribed. You will no longer receive daily digest emails.
          </p>
          <Link to="/" style={styles.homeLink}>
            Want to subscribe again?
          </Link>
        </div>
      </div>
    )
  }

  if (status === 'error') {
    return (
      <div style={styles.container}>
        <div style={styles.card}>
          <div style={styles.errorIcon}>
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#dc2626" strokeWidth="2">
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="15" y1="9" x2="9" y2="15"></line>
              <line x1="9" y1="9" x2="15" y2="15"></line>
            </svg>
          </div>
          <h1 style={styles.title}>Error</h1>
          <p style={styles.text}>{error}</p>
          <Link to="/" style={styles.homeLink}>
            Go to homepage
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <h1 style={styles.title}>Unsubscribe</h1>
        <p style={styles.text}>
          Are you sure you want to unsubscribe from your daily digest?
          {subscription && (
            <>
              <br />
              <br />
              <strong>Topic:</strong> {subscription.prompt.length > 100
                ? subscription.prompt.substring(0, 100) + '...'
                : subscription.prompt}
            </>
          )}
        </p>
        <button
          onClick={handleUnsubscribe}
          disabled={status === 'loading'}
          style={{
            ...styles.button,
            ...(status === 'loading' ? styles.buttonDisabled : {}),
          }}
        >
          {status === 'loading' ? 'Unsubscribing...' : 'Yes, Unsubscribe'}
        </button>
        <Link to="/" style={styles.cancelLink}>
          Cancel and go back
        </Link>
      </div>
    </div>
  )
}
