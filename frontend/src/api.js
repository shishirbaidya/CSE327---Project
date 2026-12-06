// Every page calls api('/path'). The login token is attached automatically,
// matching security.optional_user() on the server ("Authorization: Bearer <token>").
export async function api(path, { method = 'GET', body } = {}) {
  const headers = {};
  const token = localStorage.getItem('token');
  if (token) headers.Authorization = `Bearer ${token}`;

  let payload;
  if (body instanceof FormData) {
    payload = body;                                  // photo uploads: the browser sets multipart/form-data itself
  } else if (body) {
    headers['Content-Type'] = 'application/json';
    payload = JSON.stringify(body);
  }

  const res = await fetch('/api' + path, { method, headers, body: payload });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || 'Something went wrong');   // the server always answers {"error": "..."}
  return data;
}

export const money = (n) => `৳${Number(n).toLocaleString()}`;
export const label = (s) => s.replaceAll('_', ' ').toLowerCase();
