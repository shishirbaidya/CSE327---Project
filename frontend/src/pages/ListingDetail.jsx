import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { api, money, label } from '../api.js';
import { useAuth } from '../AuthContext.jsx';

// One page, three viewpoints: visitor, buyer, seller. The buttons shown depend on who you are and the listing status;
// the server enforces the same rules, so hiding a button is only for convenience.
export default function ListingDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const nav = useNavigate();
  const [l, setL] = useState(null);
  const [requests, setRequests] = useState([]);
  const [text, setText] = useState('');
  const [reason, setReason] = useState('');
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');

  const load = async () => {
    try {
      const listing = await api(`/listings/${id}`);
      setL(listing);
      if (user && user.id === listing.seller.id) setRequests(await api(`/listings/${id}/requests`));
    } catch (x) { setErr(x.message); }
  };
  useEffect(() => { load(); }, [id, user]);

  // Runs an API call, shows success or the server's error, then reloads fresh data.
  const act = async (fn, ok) => {
    setErr(''); setMsg('');
    try { await fn(); setMsg(ok); await load(); } catch (x) { setErr(x.message); await load(); }
  };

  if (!l) return err ? <p className="error" role="alert">{err}</p> : <p>Loading…</p>;
  const isOwner = user && user.id === l.seller.id;
  const post = (path, body) => api(path, { method: 'POST', body });

  return (
    <article className="card">
      <div className="split">
        <div className="photos">
          {l.photos.length ? l.photos.map((p) => <img key={p.id} src={p.imageUrl} alt={`Photo of ${l.title}`} />) : <div className="noimg">No photo</div>}
        </div>
        <div>
          <h1>{l.title}</h1>
          <p className="price big">{money(l.askingPrice)} <span className={`badge ${l.saleStatus}`}>{label(l.saleStatus)}</span></p>
          <p className="meta">{label(l.itemCondition)} · {l.category.name} · sold by {l.seller.displayName}</p>
          <p>{l.description || 'No description provided.'}</p>
          {l.hidden && <p className="error">This listing is hidden from the public by an administrator.</p>}
        </div>
      </div>

      {msg && <p className="ok" role="status">{msg}</p>}
      {err && <p className="error" role="alert">{err}</p>}

      {!user && <p className="note"><Link to="/auth">Sign in</Link> with your university email to request this item or message the seller.</p>}
      {user && !user.canTrade && <p className="note">Verify your university email to trade. <Link to="/auth">Verify now</Link></p>}

      {/* ---------- Buyer view ---------- */}
      {user?.canTrade && !isOwner && (<>
        {l.saleStatus === 'AVAILABLE'
          ? <button className="primary" onClick={() => act(() => post(`/listings/${id}/requests`), 'Request sent. Track it under My activity.')}>Request item</button>
          : <p className="note">This item is no longer available.</p>}

        <form onSubmit={(e) => { e.preventDefault(); act(async () => { await post(`/listings/${id}/messages`, { recipientId: l.seller.id, body: text }); setText(''); }, 'Message sent. Continue in Messages.'); }}>
          <label htmlFor="m">Message the seller</label>
          <textarea id="m" rows="2" value={text} onChange={(e) => setText(e.target.value)} required />
          <button>Send message</button>
        </form>

        <details>
          <summary>Report this listing</summary>
          <form onSubmit={(e) => { e.preventDefault(); act(async () => { await post(`/listings/${id}/report`, { reason }); setReason(''); }, 'Report sent to administrators.'); }}>
            <label htmlFor="r">What is wrong with it?</label>
            <textarea id="r" rows="2" value={reason} onChange={(e) => setReason(e.target.value)} required />
            <button>Send report</button>
          </form>
        </details>
      </>)}

      {/* ---------- Seller view ---------- */}
      {isOwner && (<section>
        <div className="row">
          {l.saleStatus === 'AVAILABLE' && <>
            <Link className="btn" to={`/sell/${id}`}>Edit listing</Link>
            <button onClick={() => act(async () => { await api(`/listings/${id}`, { method: 'DELETE' }); nav('/activity'); }, 'Withdrawn')}>Withdraw listing</button>
          </>}
        </div>
        <h2>Purchase requests</h2>
        {requests.length === 0 && <p className="empty">No requests yet.</p>}
        <ul className="list">
          {requests.map((r) => (
            <li key={r.id} className="row between">
              <span><strong>{r.buyer.displayName}</strong> <span className={`badge ${r.status}`}>{label(r.status)}</span></span>
              <span className="row">
                {r.status === 'PENDING' && <>
                  <button className="primary" onClick={() => act(() => post(`/requests/${r.id}/accept`), 'Accepted. The item is now reserved.')}>Accept</button>
                  <button onClick={() => act(() => post(`/requests/${r.id}/decline`), 'Request declined.')}>Decline</button>
                </>}
                {r.status === 'ACCEPTED' && <button className="primary" onClick={() => act(() => post(`/requests/${r.id}/complete`), 'Marked as sold.')}>Mark as sold</button>}
              </span>
            </li>
          ))}
        </ul>
      </section>)}
    </article>
  );
}
