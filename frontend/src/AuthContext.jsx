import { createContext, useContext, useEffect, useState } from 'react';
import { api } from './api.js';

// Holds "who is signed in" for the whole app. user = { id, displayName, role, canTrade } or null.
const Ctx = createContext(null);
export const useAuth = () => useContext(Ctx);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);

  const refresh = async () => {
    if (!localStorage.getItem('token')) return setUser(null);
    try { setUser(await api('/auth/me')); }
    catch { localStorage.removeItem('token'); setUser(null); }
  };

  useEffect(() => { refresh().finally(() => setReady(true)); }, []);

  const login = async (email, password) => {
    const r = await api('/auth/login', { method: 'POST', body: { email, password } });
    localStorage.setItem('token', r.token);
    setUser(r.user);
  };
  const logout = () => { localStorage.removeItem('token'); setUser(null); };

  return <Ctx.Provider value={{ user, ready, login, logout, refresh }}>{children}</Ctx.Provider>;
}
