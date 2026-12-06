import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, money, label } from '../api.js';

// "Track request" (buyer) and "my listings" (seller) in one place: one account, both roles.
export default function Activity() {
  const [requests, setRequests] = useState([]);
  const [listings, setListings] = useState([]);
  useEffect(() => { api('/requests/mine').then(setRequests); api('/listings/mine').then(setListings); }, []);

  return (
    <>
      <section className="card">
        <h2>Items I requested</h2>
        {requests.length === 0 && <p className="empty">You have not requested anything yet. <Link to="/browse">Browse items</Link></p>}
        <ul className="list">
          {requests.map((r) => (
            <li key={r.id} className="row between">
              <Link to={`/listing/${r.listing.id}`}>{r.listing.title}</Link>
              <span className={`badge ${r.status}`}>{label(r.status)}</span>
            </li>
          ))}
        </ul>
      </section>
      <section className="card">
        <h2>My listings</h2>
        {listings.length === 0 && <p className="empty">Nothing listed yet. <Link to="/sell">Sell an item</Link></p>}
        <ul className="list">
          {listings.map((l) => (
            <li key={l.id} className="row between">
              <Link to={`/listing/${l.id}`}>{l.title} · {money(l.askingPrice)}</Link>
              <span className={`badge ${l.saleStatus}`}>{label(l.saleStatus)}</span>
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}
