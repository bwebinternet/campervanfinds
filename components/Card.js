export default function Card({ g, variant = '' }) {
  return (
    <a className={`card ${variant}`} href={`/guides/${g.slug}/`}>
      <div className="ph"><img src={g.image} alt={g.image_alt || ''} loading="lazy" /></div>
      <div>
        <div className="k" style={{ marginTop: variant === 'row' ? 0 : 16 }}>{g.cat?.name}</div>
        <h3>{g.title}</h3>
        <p>{g.dek}</p>
      </div>
    </a>
  );
}
