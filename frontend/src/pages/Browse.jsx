import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { api, label } from '../api.js';
import ListingTile from '../components/ListingTile.jsx';

// FR3 Discovery: the filters become query parameters of GET /api/listings.
// The Home page links here with ?q=... or ?categoryId=..., which we read from the URL.
export default function Browse() {
  const [params] = useSearchParams();
  const [cats, setCats] = useState([]);
  const [items, setItems] = useState([]);
  const [error, setError] = useState('');
  const [f, setF] = useState({ q: '', categoryId: '', min: '', max: '', condition: '' });
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  const run = (filters) => {
    const p = new URLSearchParams();
    Object.entries(filters).forEach(([k, v]) => v && p.set(k, v));   // skip empty filters
    setError('');
    api('/listings?' + p).then(setItems).catch((x) => setError(x.message));
  };

  useEffect(() => { api('/categories').then(setCats); }, []);
  useEffect(() => {                                   // runs on first load and whenever the URL changes
    const next = { ...f, q: params.get('q') || '', categoryId: params.get('categoryId') || '' };
    setF(next);
    run(next);
  }, [params]);

  return (
    <>
      <h1>Browse items</h1>
      <form className="filters" onSubmit={(e) => { e.preventDefault(); run(f); }} role="search">
        <div className="grow"><label htmlFor="q">Search</label>
          <input id="q" placeholder="Title or keyword" value={f.q} onChange={set('q')} /></div>
        <div><label htmlFor="cat">Category</label>
          <select id="cat" value={f.categoryId} onChange={set('categoryId')}>
            <option value="">All</option>
            {cats.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select></div>
        <div><label htmlFor="cond">Condition</label>
          <select id="cond" value={f.condition} onChange={set('condition')}>
            <option value="">Any</option>
            {['NEW', 'LIKE_NEW', 'USED', 'WORN'].map((c) => <option key={c} value={c}>{label(c)}</option>)}
          </select></div>
        <div><label htmlFor="min">Min ৳</label><input id="min" type="number" min="0" value={f.min} onChange={set('min')} /></div>
        <div><label htmlFor="max">Max ৳</label><input id="max" type="number" min="0" value={f.max} onChange={set('max')} /></div>
        <button className="primary">Search</button>
      </form>

      {error && <p className="error" role="alert">{error}</p>}
      {items.length === 0 && !error && <p className="empty">No available items match. Try fewer filters.</p>}
      <ul className="grid">{items.map((l) => <li key={l.id}><ListingTile l={l} /></li>)}</ul>
    </>
  );
}
