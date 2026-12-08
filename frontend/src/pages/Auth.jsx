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
  const [err, setErr] = useState('');
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const chooseMode = (nextMode) => { setMode(nextMode); setErr(''); };

  const run = (fn) => async (e) => {
    e.preventDefault(); setErr('');
    try { await fn(); } catch (x) { setErr(x.message); }
  };

  const submitLogin = run(async () => { await login(f.email, f.password); nav('/'); });
  const submitRegister = run(async () => {
    await api('/auth/register', { method: 'POST', body: f });
    await login(f.email, f.password);
    nav('/');
  });

  return (
    <section className="auth-layout">
      <div className="auth-intro">
        <p className="eyebrow">North South University</p>
        <h1>Make campus essentials go further.</h1>
        <p>Sign in to pick up where you left off, or create an account to trade with fellow students.</p>
      </div>

      <div className="auth-card">
        <div className="auth-switch" aria-label="Account options">
          <button type="button" aria-pressed={mode === 'login'} onClick={() => chooseMode('login')}>Sign in</button>
          <button type="button" aria-pressed={mode === 'register'} onClick={() => chooseMode('register')}>Create account</button>
        </div>

        <h2>{mode === 'login' ? 'Welcome back' : 'Create your account'}</h2>
        <p className="auth-subtitle">{mode === 'login' ? 'Sign in with your North South University email.' : 'A few details to get started.'}</p>

        <form className="auth-form" onSubmit={mode === 'login' ? submitLogin : submitRegister}>
          {mode === 'register' && <>
            <label htmlFor="dn">Display name</label>
            <input id="dn" autoComplete="name" value={f.displayName} onChange={set('displayName')} required />
          </>}
          <label htmlFor="em">University email</label>
          <input id="em" type="email" autoComplete="email" placeholder="you@northsouth.edu" value={f.email} onChange={set('email')} required />
          <label htmlFor="pw">Password</label>
          <input id="pw" type="password" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} minLength={6} value={f.password} onChange={set('password')} required />
          <button className="primary form-submit" type="submit">{mode === 'login' ? 'Sign in' : 'Create account'}</button>
        </form>

        {err && <p className="error" role="alert">{err}</p>}
      </div>
    </section>
  );
}
