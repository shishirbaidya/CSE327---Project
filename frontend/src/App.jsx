import { useState } from 'react';
import { Link, NavLink, Navigate, Route, Routes } from 'react-router-dom';
import { useAuth } from './AuthContext.jsx';
import Home from './pages/Home.jsx';
import Browse from './pages/Browse.jsx';
import ListingDetail from './pages/ListingDetail.jsx';
import Sell from './pages/Sell.jsx';
import Activity from './pages/Activity.jsx';
import Messages from './pages/Messages.jsx';
import Auth from './pages/Auth.jsx';
import Admin from './pages/Admin.jsx';

// Redirects visitors to the sign-in page. (The server still re-checks permissions on every call.)
function RequireAuth({ children, admin }) {
  const { user, ready } = useAuth();
  if (!ready) return <p>Loading…</p>;
  if (!user) return <Navigate to="/auth" replace />;
  if (admin && user.role !== 'ADMIN') return <Navigate to="/" replace />;
  return children;
}

export default function App() {
  const { user, logout } = useAuth();
  const [navOpen, setNavOpen] = useState(false);
  const closeNav = () => setNavOpen(false);

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="top">
          <Link to="/" className="brand" onClick={closeNav}>
            <span className="brand-mark" aria-hidden="true">U</span>
            <span className="brand-copy"><strong>UniTrade</strong><small>North South University</small></span>
          </Link>
          <button
            className="menu-toggle"
            type="button"
            aria-label={navOpen ? 'Close navigation' : 'Open navigation'}
            aria-expanded={navOpen}
            aria-controls="primary-navigation"
            onClick={() => setNavOpen((open) => !open)}
          >
            <span aria-hidden="true">{navOpen ? '×' : '☰'}</span>
          </button>
          <nav id="primary-navigation" className={`primary-nav${navOpen ? ' is-open' : ''}`} aria-label="Main navigation">
            <NavLink to="/" end onClick={closeNav}>Home</NavLink>
            <NavLink to="/browse" onClick={closeNav}>Browse</NavLink>
            {user && <>
              <NavLink to="/sell" onClick={closeNav}>Sell</NavLink>
              <NavLink to="/activity" onClick={closeNav}>My activity</NavLink>
              <NavLink to="/messages" onClick={closeNav}>Messages</NavLink>
              {user.role === 'ADMIN' && <NavLink to="/admin" onClick={closeNav}>Reports</NavLink>}
              <button className="link" type="button" onClick={() => { logout(); closeNav(); }}>Sign out</button>
            </>}
            {!user && <NavLink to="/auth" onClick={closeNav}>Sign in</NavLink>}
          </nav>
        </div>
      </header>
      <main id="main-content">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/browse" element={<Browse />} />
          <Route path="/listing/:id" element={<ListingDetail />} />
          <Route path="/auth" element={<Auth />} />
          <Route path="/sell" element={<RequireAuth><Sell /></RequireAuth>} />
          <Route path="/sell/:id" element={<RequireAuth><Sell /></RequireAuth>} />
          <Route path="/activity" element={<RequireAuth><Activity /></RequireAuth>} />
          <Route path="/messages" element={<RequireAuth><Messages /></RequireAuth>} />
          <Route path="/admin" element={<RequireAuth admin><Admin /></RequireAuth>} />
        </Routes>
      </main>
    </div>
  );
}
