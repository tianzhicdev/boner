import { useState, useEffect } from 'react'

const styles = {
  form: {
    display: 'flex',
    flexDirection: 'column',
    gap: '1.5rem',
  },
  formGroup: {
    display: 'flex',
    flexDirection: 'column',
    gap: '0.5rem',
  },
  label: {
    fontWeight: '600',
    fontSize: '0.875rem',
    color: '#374151',
  },
  input: {
    padding: '0.75rem 1rem',
    border: '1px solid #d1d5db',
    borderRadius: '0.5rem',
    fontSize: '1rem',
    transition: 'border-color 0.2s, box-shadow 0.2s',
    outline: 'none',
  },
  textarea: {
    padding: '0.75rem 1rem',
    border: '1px solid #d1d5db',
    borderRadius: '0.5rem',
    fontSize: '1rem',
    minHeight: '120px',
    resize: 'vertical',
    fontFamily: 'inherit',
    outline: 'none',
  },
  select: {
    padding: '0.75rem 1rem',
    border: '1px solid #d1d5db',
    borderRadius: '0.5rem',
    fontSize: '1rem',
    backgroundColor: 'white',
    outline: 'none',
  },
  row: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: '1rem',
  },
  charCount: {
    fontSize: '0.75rem',
    color: '#6b7280',
    textAlign: 'right',
  },
  button: {
    padding: '0.875rem 1.5rem',
    backgroundColor: '#3b82f6',
    color: 'white',
    border: 'none',
    borderRadius: '0.5rem',
    fontSize: '1rem',
    fontWeight: '600',
    cursor: 'pointer',
    transition: 'background-color 0.2s',
  },
  buttonDisabled: {
    backgroundColor: '#9ca3af',
    cursor: 'not-allowed',
  },
  error: {
    color: '#dc2626',
    fontSize: '0.875rem',
    padding: '0.75rem',
    backgroundColor: '#fef2f2',
    borderRadius: '0.5rem',
    border: '1px solid #fecaca',
  },
  success: {
    color: '#059669',
    fontSize: '0.875rem',
    padding: '1rem',
    backgroundColor: '#ecfdf5',
    borderRadius: '0.5rem',
    border: '1px solid #a7f3d0',
  },
  helpText: {
    fontSize: '0.75rem',
    color: '#6b7280',
    marginTop: '0.25rem',
  },
}

export default function SubscribeForm() {
  const [formData, setFormData] = useState({
    email: '',
    prompt: '',
    send_time: '09:00',
    timezone: '',
  })
  const [timezones, setTimezones] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)

  useEffect(() => {
    // Auto-detect timezone
    const detectedTz = Intl.DateTimeFormat().resolvedOptions().timeZone
    setFormData((prev) => ({ ...prev, timezone: detectedTz }))

    // Fetch available timezones
    fetch('/api/timezones')
      .then((res) => res.json())
      .then((data) => {
        setTimezones(data.timezones || [])
        // If detected timezone is not in list, add it
        if (!data.timezones?.includes(detectedTz)) {
          setTimezones((prev) => [detectedTz, ...prev])
        }
      })
      .catch(() => {
        // Fallback timezones if API fails
        setTimezones([
          'America/New_York',
          'America/Chicago',
          'America/Denver',
          'America/Los_Angeles',
          'Europe/London',
          'Europe/Paris',
          'Asia/Tokyo',
          'UTC',
        ])
      })
  }, [])

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData((prev) => ({ ...prev, [name]: value }))
    setError(null)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setSuccess(null)

    try {
      const response = await fetch('/api/subscriptions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.errors?.join(', ') || data.error || 'Failed to create subscription')
      }

      setSuccess({
        message: data.message,
        id: data.id,
      })
      setFormData({
        email: '',
        prompt: '',
        send_time: '09:00',
        timezone: formData.timezone,
      })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  if (success) {
    return (
      <div style={styles.success}>
        <h3 style={{ marginBottom: '0.5rem', color: '#059669' }}>Subscription Created!</h3>
        <p>{success.message}</p>
        <p style={{ marginTop: '0.5rem', fontSize: '0.75rem', color: '#6b7280' }}>
          Subscription ID: {success.id}
        </p>
        <button
          onClick={() => setSuccess(null)}
          style={{ ...styles.button, marginTop: '1rem', backgroundColor: '#059669' }}
        >
          Create Another
        </button>
      </div>
    )
  }

  return (
    <form onSubmit={handleSubmit} style={styles.form}>
      {error && <div style={styles.error}>{error}</div>}

      <div style={styles.formGroup}>
        <label htmlFor="email" style={styles.label}>
          Email Address
        </label>
        <input
          type="email"
          id="email"
          name="email"
          value={formData.email}
          onChange={handleChange}
          placeholder="you@example.com"
          required
          style={styles.input}
        />
      </div>

      <div style={styles.formGroup}>
        <label htmlFor="prompt" style={styles.label}>
          What topics do you want in your digest?
        </label>
        <textarea
          id="prompt"
          name="prompt"
          value={formData.prompt}
          onChange={handleChange}
          placeholder="e.g., Bitcoin price movements, Fed policy updates, and major tech earnings..."
          required
          maxLength={2000}
          style={styles.textarea}
        />
        <div style={styles.charCount}>{formData.prompt.length}/2000</div>
        <p style={styles.helpText}>
          Be specific about your interests. The more detail you provide, the more relevant your digest will be.
        </p>
      </div>

      <div style={styles.row}>
        <div style={styles.formGroup}>
          <label htmlFor="send_time" style={styles.label}>
            Delivery Time
          </label>
          <input
            type="time"
            id="send_time"
            name="send_time"
            value={formData.send_time}
            onChange={handleChange}
            required
            style={styles.input}
          />
        </div>

        <div style={styles.formGroup}>
          <label htmlFor="timezone" style={styles.label}>
            Timezone
          </label>
          <select
            id="timezone"
            name="timezone"
            value={formData.timezone}
            onChange={handleChange}
            required
            style={styles.select}
          >
            {timezones.map((tz) => (
              <option key={tz} value={tz}>
                {tz.replace(/_/g, ' ')}
              </option>
            ))}
          </select>
        </div>
      </div>

      <button
        type="submit"
        disabled={loading}
        style={{
          ...styles.button,
          ...(loading ? styles.buttonDisabled : {}),
        }}
      >
        {loading ? 'Creating...' : 'Subscribe to Daily Digest'}
      </button>
    </form>
  )
}
