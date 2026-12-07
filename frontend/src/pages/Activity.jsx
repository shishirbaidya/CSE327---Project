import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, money, label } from '../api.js';

// "Track request" (buyer) and "my listings" (seller) in one place: one account, both roles.
export default function Activity() {
  const [requests, setRequests] = useState([]);
  const [listings, setListings] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [notificationError, setNotificationError] = useState('');
  useEffect(() => {
    api('/requests/mine').then(setRequests);
    api('/listings/mine').then(setListings);
    api('/notifications').then(setNotifications).catch((e) => setNotificationError(e.message));
  }, []);

  const markRead = async (id) => {
    setNotificationError('');
    try {
      const updated = await api(`/notifications/${id}/read`, { method: 'POST' });
      setNotifications((all) => all.map((n) => n.id === id ? updated : n));
    } catch (e) {
      setNotificationError(e.message);
    }
  };

  return (
    <>
      <section className="card">
        <h2>Notifications</h2>
        {notificationError && <p className="error" role="alert">{notificationError}</p>}
        {notifications.length === 0 && !notificationError && <p className="empty">You have no notifications yet.</p>}
        <ul className="list">
          {notifications.map((n) => (
            <li key={n.id} className="row between">
              <span>
                <Link to={n.link}>{n.message}</Link><br />
                <small>{new Date(n.createdAt).toLocaleString()}</small>
              </span>
              {n.isRead
                ? <span className="badge">Read</span>
                : <button onClick={() => markRead(n.id)}>Mark read</button>}
            </li>
          ))}
        </ul>
      </section>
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
