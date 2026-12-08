import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from '../api.js';
import ListingTile from '../components/ListingTile.jsx';

const STEPS = [
  ['List it', 'Upload a photo, set a price and describe any wear.'],
  ['Message', 'Ask the seller about condition or availability.'],
  ['Request', 'Send a purchase request. The seller accepts one and the item is reserved for you.'],
  ['Meet on campus', 'Inspect the item, pay in person, and the seller marks it sold.'],
];

export default function Home() {
  const nav = useNavigate();
  const [q, setQ] = useState('');
  const [cats, setCats] = useState([]);
  const [latest, setLatest] = useState([]);
  const [categoriesLoading, setCategoriesLoading] = useState(true);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState('');

  useEffect(() => {
    let active = true;
    api('/categories')
      .then((items) => { if (active) setCats(items); })
      .catch((error) => { if (active) setLoadError(error.message); })
      .finally(() => { if (active) setCategoriesLoading(false); });
    api('/listings')
      .then((all) => { if (active) setLatest(all.slice(0, 8)); }) // newest first
      .catch((error) => { if (active) setLoadError(error.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  const search = (e) => { e.preventDefault(); nav(`/browse?q=${encodeURIComponent(q)}`); };

  return (
    <>
      <section className="hero">
        <div className="hero-copy">
          <p className="eyebrow">North South University · Student marketplace</p>
          <h1>Good finds.<br />Right here on campus.</h1>
          <p className="lead">Pass books, calculators and everyday essentials from one student to another. Find what you need and meet up on campus.</p>
          <form className="herosearch" onSubmit={search} role="search">
            <label htmlFor="hq" className="sr">Search items</label>
            <input id="hq" placeholder="Search books, calculators and more" value={q} onChange={(e) => setQ(e.target.value)} />
            <button className="search-submit" type="submit">Search</button>
          </form>
          <div className="hero-actions">
            <Link className="btn btn-primary" to="/browse">Browse listings</Link>
            <Link className="btn btn-secondary" to="/sell">List an item</Link>
          </div>
        </div>
        <aside className="hero-aside" aria-label="How the campus marketplace works">
          <h2>A simpler campus exchange</h2>
          <ul className="hero-points">
            <li><span aria-hidden="true">01</span><div>Explore useful things listed by fellow students.</div></li>
            <li><span aria-hidden="true">02</span><div>Message and agree on a convenient campus meetup.</div></li>
            <li><span aria-hidden="true">03</span><div>Inspect the item and complete the handover in person.</div></li>
          </ul>
        </aside>
      </section>

      <section className="content-section">
        <div className="section-heading">
          <div><p className="eyebrow">Explore</p><h2>Shop by category</h2></div>
        </div>
        {cats.length > 0
          ? <ul className="cats">{cats.map((c) => <li key={c.id}><Link to={`/browse?categoryId=${c.id}`}>{c.name}</Link></li>)}</ul>
          : <p className="empty" role={categoriesLoading ? 'status' : undefined}>{categoriesLoading ? 'Loading categories…' : 'Categories will appear here when the catalog is available.'}</p>}
      </section>

      <section className="content-section">
        <div className="section-heading">
          <div><p className="eyebrow">Fresh from campus</p><h2>Recently listed</h2></div>
          <Link to="/browse">See all listings <span aria-hidden="true">→</span></Link>
        </div>
        {loadError && <p className="error" role="alert">Could not load the marketplace. Check that the backend is running and try refreshing.</p>}
        {loading && <p className="empty" role="status">Loading listings…</p>}
        {!loading && !loadError && latest.length === 0 && <p className="empty">No listings yet. <Link to="/sell">Be the first to list an item.</Link></p>}
        <ul className="grid">{latest.map((l) => <li key={l.id}><ListingTile l={l} /></li>)}</ul>
      </section>

      <section className="content-section">
        <div className="section-heading">
          <div><p className="eyebrow">Simple from start to finish</p><h2>How UniTrade works</h2></div>
        </div>
        <ol className="steps">
          {STEPS.map(([title, text]) => <li key={title}><h3>{title}</h3><p>{text}</p></li>)}
        </ol>
      </section>
    </>
  );
}
