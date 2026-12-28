import { useState } from 'react'

export default function Admin() {
  const [key, setKey] = useState('')
  const [rows, setRows] = useState([])
  const [note, setNote] = useState('')

  async function call(url, method = 'GET') {
    const res = await fetch(url, { method, headers: { 'X-Admin-Key': key } })
    if (!res.ok) throw new Error(res.status === 401 ? 'Wrong admin key' : 'Request failed')
    return res.json()
  }

  async function load() {
    try {
      const data = await call('/admin/returns')
      setRows(data)
      setNote(data.length ? '' : 'No return requests')
    } catch (e) {
      setRows([])
      setNote(e.message)
    }
  }

  async function decide(id, decision) {
    try {
      await call(`/admin/returns/${id}/${decision}`, 'POST')
      await load()
    } catch (e) {
      setNote(e.message)
    }
  }

  return (
    <main className="chat">
      <h1>Admin: Returns</h1>
      <div className="input-row">
        <input type="password" placeholder="Admin key" value={key}
          onChange={(e) => setKey(e.target.value)} />
        <button onClick={load}>Load</button>
      </div>
      {note && <p>{note}</p>}
      <div className="messages">
        {rows.map((r) => (
          <div key={r.id} className="bubble assistant">
            <b>#{r.id} · {r.order_number} · {r.product}</b>
            <p>{r.reason}</p>
            <p>Status: {r.status}</p>
            {r.status === 'pending' && (
              <div className="input-row">
                <button onClick={() => decide(r.id, 'approved')}>Approve</button>
                <button onClick={() => decide(r.id, 'rejected')}>Reject</button>
              </div>
            )}
          </div>
        ))}
      </div>
    </main>
  )
}