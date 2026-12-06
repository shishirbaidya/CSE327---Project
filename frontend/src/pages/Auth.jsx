import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api.js';
import { useAuth } from '../AuthContext.jsx';

// FR1: register -> verify email -> sign in. The "email" is simulated: the server returns the token.
export default function Auth() {
  const { login, refresh } = useAuth();
  const nav = useNavigate();
  const [mode, setMode] = useState('login');
  const [f, setF] = useState({ email: '', password: '', displayName: '' });
  const [token, setToken] = useState('');
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  const run = (fn) => async (e) => {
    e.preventDefault(); setErr(''); setMsg('');
    try { await fn(); } catch (x) { setErr(x.message); }
  };

  const submitLogin = run(async () => { await login(f.email, f.password); nav('/'); });
  const submitRegister = run(async () => {
    const r = await api('/auth/register', { method: 'POST', body: f });
    setToken(r.verificationToken); setMsg(r.message); setMode('login');
  });
  const verify = run(async () => {
    const r = await api('/auth/verify', { method: 'POST', body: { token } });
    setMsg(r.message); setToken(''); await refresh();
  });

  return (
    <section className="card narrow">
      <div className="tabs" role="tablist">
        <button role="tab" aria-selected={mode === 'login'} onClick={() => setMode('login')}>Sign in</button>
        <button role="tab" aria-selected={mode === 'register'} onClick={() => setMode('register')}>Create account</button>
      </div>

      <form onSubmit={mode === 'login' ? submitLogin : submitRegister}>
        {mode === 'register' && <>
          <label htmlFor="dn">Display name</label>
          <input id="dn" value={f.displayName} onChange={set('displayName')} required />
        </>}
        <label htmlFor="em">University email</label>
        <input id="em" type="email" placeholder="you@northsouth.edu" value={f.email} onChange={set('email')} required />
        <label htmlFor="pw">Password</label>
        <input id="pw" type="password" minLength={6} value={f.password} onChange={set('password')} required />
        <button className="primary">{mode === 'login' ? 'Sign in' : 'Create account'}</button>
      </form>

      {token && (
        <form onSubmit={verify} className="note">
          <p>Demo mode: this is the verification code a real system would email you.</p>
          <label htmlFor="tk">Verification code</label>
          <input id="tk" value={token} onChange={(e) => setToken(e.target.value)} />
          <button className="primary">Verify email</button>
        </form>
      )}
      {msg && <p className="ok" role="status">{msg}</p>}
      {err && <p className="error" role="alert">{err}</p>}
      {mode === 'login' && <p className="hint">Demo accounts: alice@northsouth.edu / alice123, bob@northsouth.edu / bob123, admin@northsouth.edu / admin123</p>}
    </section>
  );
}
