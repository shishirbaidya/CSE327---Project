import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { api } from '../api.js';
import { useAuth } from '../AuthContext.jsx';

// FR2: the same form creates (POST /listings) or edits (PUT /listings/{id}) depending on the URL.
// It is sent as multipart FormData because it carries the photo files, not just text.
export default function Sell() {
  const { id } = useParams();
  const { user } = useAuth();
  const nav = useNavigate();
  const [cats, setCats] = useState([]);
  const [err, setErr] = useState('');
  const [files, setFiles] = useState([]);          // newly chosen photo files
  const [existing, setExisting] = useState([]);    // photos already saved (edit mode)
  const [f, setF] = useState({ title: '', description: '', askingPrice: '', categoryId: '', itemCondition: 'USED' });
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  useEffect(() => {
    api('/categories').then((c) => { setCats(c); if (!id) setF((p) => ({ ...p, categoryId: c[0]?.id ?? '' })); });
    if (id) api(`/listings/${id}`).then((l) => {
      setF({ title: l.title, description: l.description || '', askingPrice: l.askingPrice, categoryId: l.category.id, itemCondition: l.itemCondition });
      setExisting(l.photos);
    });
  }, [id]);

  const pick = (e) => {
    const chosen = [...e.target.files];
    if (chosen.length + existing.length > 5) { setErr('You can upload at most 5 photos.'); e.target.value = ''; return; }
    setErr(''); setFiles(chosen);
  };

  const submit = async (e) => {
    e.preventDefault(); setErr('');
    const fd = new FormData();
    Object.entries(f).forEach(([k, v]) => fd.append(k, v));
    files.forEach((file) => fd.append('photos', file));      // same field name repeated = a list of files
    try {
      const saved = await api(id ? `/listings/${id}` : '/listings', { method: id ? 'PUT' : 'POST', body: fd });
      nav(`/listing/${saved.id}`);
    } catch (x) { setErr(x.message); }
  };

  if (!user.canTrade) return <p className="note">Verify your university email before selling.</p>;
  return (
    <form className="card narrow" onSubmit={submit}>
      <h1>{id ? 'Edit listing' : 'Sell an item'}</h1>

      <label htmlFor="ph">Photos {id ? '(add more, optional)' : '(required, JPG/PNG/WebP, up to 5)'}</label>
      <input id="ph" type="file" accept="image/jpeg,image/png,image/webp" multiple required={!id} onChange={pick} />
      <div className="previews">
        {existing.map((p) => <img key={p.id} src={p.imageUrl} alt="Saved photo" />)}
        {files.map((file) => <img key={file.name + file.size} src={URL.createObjectURL(file)} alt={`Preview of ${file.name}`} />)}
      </div>

      <label htmlFor="t">Title (book title and edition, or calculator model)</label>
      <input id="t" value={f.title} onChange={set('title')} required />
      <label htmlFor="c">Category</label>
      <select id="c" value={f.categoryId} onChange={set('categoryId')}>{cats.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</select>
      <label htmlFor="co">Condition</label>
      <select id="co" value={f.itemCondition} onChange={set('itemCondition')}>
        {['NEW', 'LIKE_NEW', 'USED', 'WORN'].map((c) => <option key={c} value={c}>{c.replace('_', ' ').toLowerCase()}</option>)}
      </select>
      <label htmlFor="p">Asking price (৳)</label>
      <input id="p" type="number" min="0" value={f.askingPrice} onChange={set('askingPrice')} required />
      <label htmlFor="d">Description (describe any wear)</label>
      <textarea id="d" rows="4" value={f.description} onChange={set('description')} />
      <button className="primary">{id ? 'Save changes' : 'Publish listing'}</button>
      {err && <p className="error" role="alert">{err}</p>}
    </form>
  );
}
