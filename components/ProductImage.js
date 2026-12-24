// Product photo on a light tile; without a photo, a large index number stands in.
export default function ProductImage({ p, n, big }) {
  return (
    <div className="pi">
      {big && p.image && <span className="num">{String(n).padStart(2, '0')}</span>}
      {p.image ? <img src={p.image} alt={p.name} loading="lazy" /> : <b>{String(n).padStart(2, '0')}</b>}
    </div>
  );
}
