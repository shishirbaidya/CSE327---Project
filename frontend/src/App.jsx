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
  return (
    <>
      <header className="top">
        <Link to="/" className="brand">
          <img src="/nsu-logo.png" alt="" onError={(e) => (e.currentTarget.style.display = 'none')} />
          <span>North South <b>UniTrade</b></span>
        </Link>
        <nav aria-label="Main">
          <NavLink to="/" end>Home</NavLink>
          <NavLink to="/browse">Browse</NavLink>
          {user && <>
            <NavLink to="/sell">Sell</NavLink>
            <NavLink to="/activity">My activity</NavLink>
            <NavLink to="/messages">Messages</NavLink>
            {user.role === 'ADMIN' && <NavLink to="/admin">Reports</NavLink>}
            <button className="link" onClick={logout}>Sign out ({user.displayName})</button>
          </>}
          {!user && <NavLink to="/auth">Sign in</NavLink>}
        </nav>
      </header>
      <main>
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
      <footer className="foot">UniTrade · CSE327 Software Engineering project, North South University · Payment and handover happen in person on campus.</footer>
    </>
  );
}
