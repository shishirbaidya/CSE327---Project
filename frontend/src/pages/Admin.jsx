import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api.js';

// FR7: the administrator either dismisses a report or hides the listing from public view.
export default function Admin() {
  const [reports, setReports] = useState([]);
  const [err, setErr] = useState('');
  const load = () => api('/admin/reports').then(setReports).catch((x) => setErr(x.message));
  useEffect(() => { load(); }, []);

  const decide = async (id, decision) => {
    try { await api(`/admin/reports/${id}/resolve`, { method: 'POST', body: { decision } }); load(); }
    catch (x) { setErr(x.message); }
  };

  return (
    <section className="card">
      <h1>Reported listings</h1>
      {err && <p className="error" role="alert">{err}</p>}
      {reports.length === 0 && <p className="empty">No open reports.</p>}
      <ul className="list">
        {reports.map((r) => (
          <li key={r.id}>
            <p><Link to={`/listing/${r.listing.id}`}>{r.listing.title}</Link> · reported by {r.reporter.displayName}</p>
            <p className="meta">“{r.reason}”</p>
            <div className="row">
              <button onClick={() => decide(r.id, 'DISMISSED')}>Dismiss report</button>
              <button className="danger" onClick={() => decide(r.id, 'HIDDEN')}>Hide listing</button>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
