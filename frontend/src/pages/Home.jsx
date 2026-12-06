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

  useEffect(() => {
    api('/categories').then(setCats).catch(() => {});
    api('/listings').then((all) => setLatest(all.slice(0, 8))).catch(() => {});   // newest first
  }, []);

  const search = (e) => { e.preventDefault(); nav(`/browse?q=${encodeURIComponent(q)}`); };

  return (
    <>
      <section className="hero">
        <p className="motto">North South University</p>
        <h1>UniTrade</h1>
        <p className="lead">Seek knowledge, then pass the books on. Buy and sell textbooks, calculators and electronics with fellow students.</p>
        <form className="herosearch" onSubmit={search} role="search">
          <label htmlFor="hq" className="sr">Search items</label>
          <input id="hq" placeholder="Search a book title, edition or calculator model" value={q} onChange={(e) => setQ(e.target.value)} />
          <button className="gold">Search</button>
        </form>
        <p className="row center"><Link className="btn light" to="/browse">Browse all items</Link><Link className="btn light" to="/sell">Sell an item</Link></p>
      </section>

      <section>
        <h2>Shop by category</h2>
        <ul className="cats">
          {cats.map((c) => <li key={c.id}><Link to={`/browse?categoryId=${c.id}`}>{c.name}</Link></li>)}
        </ul>
      </section>

      <section>
        <div className="row between"><h2>Just listed</h2><Link to="/browse">See all</Link></div>
        {latest.length === 0 && <p className="empty">Nothing listed yet. Be the first to <Link to="/sell">sell something</Link>.</p>}
        <ul className="grid">{latest.map((l) => <li key={l.id}><ListingTile l={l} /></li>)}</ul>
      </section>

      <section>
        <h2>How UniTrade works</h2>
        <ol className="steps">
          {STEPS.map(([title, text]) => <li key={title}><h3>{title}</h3><p>{text}</p></li>)}
        </ol>
      </section>
    </>
  );
}
