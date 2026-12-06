import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api.js';
import { useAuth } from '../AuthContext.jsx';

// FR4: GET /api/messages returns only MY messages; we group them into one thread per (listing, other person).
export default function Messages() {
  const { user } = useAuth();
  const [all, setAll] = useState([]);
  const [sel, setSel] = useState(null);
  const [text, setText] = useState('');
  const [err, setErr] = useState('');
  const load = () => api('/messages').then(setAll).catch((x) => setErr(x.message));
  useEffect(() => { load(); }, []);

  const threads = {};
  all.forEach((m) => {
    const other = m.sender.id === user.id ? m.recipient : m.sender;
    const key = `${m.listing.id}:${other.id}`;
    (threads[key] ??= { key, listing: m.listing, other, msgs: [] }).msgs.push(m);
  });
  const list = Object.values(threads);
  const cur = list.find((t) => t.key === sel) ?? list[0];

  const send = async (e) => {
    e.preventDefault(); setErr('');
    try {
      await api(`/listings/${cur.listing.id}/messages`, { method: 'POST', body: { recipientId: cur.other.id, body: text } });
      setText(''); load();
    } catch (x) { setErr(x.message); }
  };

  if (!cur) return <p className="empty">No messages yet. Open an item and message its seller.</p>;
  return (
    <div className="chat">
      <ul className="threads" aria-label="Conversations">
        {list.map((t) => (
          <li key={t.key}>
            <button aria-current={t.key === cur.key} onClick={() => setSel(t.key)}>
              <strong>{t.other.displayName}</strong><br /><small>{t.listing.title}</small>
            </button>
          </li>
        ))}
      </ul>
      <section className="card">
        <h2><Link to={`/listing/${cur.listing.id}`}>{cur.listing.title}</Link> <small>with {cur.other.displayName}</small></h2>
        <ul className="bubbles">
          {cur.msgs.map((m) => <li key={m.id} className={m.sender.id === user.id ? 'mine' : ''}>{m.body}</li>)}
        </ul>
        <form onSubmit={send} className="row">
          <label htmlFor="reply" className="sr">Reply</label>
          <input id="reply" className="grow" value={text} onChange={(e) => setText(e.target.value)} placeholder="Agree a campus meeting place…" required />
          <button className="primary">Send</button>
        </form>
        {err && <p className="error" role="alert">{err}</p>}
      </section>
    </div>
  );
}
