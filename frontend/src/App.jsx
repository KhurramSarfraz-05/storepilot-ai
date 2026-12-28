import { useState } from 'react'

export default function App() {
  const [messages, setMessages] = useState([])
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function send() {
    if (!text.trim() || loading) return
    const history = [...messages, { role: 'user', content: text.trim() }]
    setMessages(history)
    setText('')
    setError('')
    setLoading(true)
    try {
      const res = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          messages: history.slice(-19).map((m) => ({
            role: m.role,
            content: m.content.slice(0, 2000),
          })),
        }),
      })
      if (!res.ok) throw new Error()
      const data = await res.json()
      setMessages([...history, { role: 'assistant', content: data.reply }])
    } catch {
      setError('Assistant is unavailable. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="chat">
      <h1>StorePilot AI</h1>
      <div className="messages">
        {messages.length === 0 && <p>Ask about products, orders or returns.</p>}
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>{m.content}</div>
        ))}
        {loading && <div className="bubble assistant">Typing…</div>}
      </div>
      {error && <p className="error">{error}</p>}
      <div className="input-row">
        <input
          value={text}
          maxLength={2000}
          placeholder="Type your message"
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && send()}
        />
        <button onClick={send} disabled={loading}>Send</button>
      </div>
    </main>
  )
}