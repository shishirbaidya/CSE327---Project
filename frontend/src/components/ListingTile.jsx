import { Link } from 'react-router-dom';
import { money, label } from '../api.js';

// One item card, used on the Home page and on the Browse page.
export default function ListingTile({ l }) {
  return (
    <Link to={`/listing/${l.id}`} className="tile">
      {l.photos[0] ? <img src={l.photos[0].imageUrl} alt={`Photo of ${l.title}`} /> : <div className="noimg">No photo</div>}
      <h3>{l.title}</h3>
      <p className="price">{money(l.askingPrice)}</p>
      <p className="meta">{label(l.itemCondition)} · {l.category.name}</p>
    </Link>
  );
}
