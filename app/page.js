import Card from '../components/Card';
import ProductImage from '../components/ProductImage';
import { guides, categories, allPicks } from '../lib/data';

export default function Home() {
  const [lead, ...rest] = guides;
  const picks = allPicks.filter(p => p.n === 1).slice(0, 8);
  return (
    <main>
      {lead && <section className="hero">
        <img src="/img/hero-desert.jpg" alt="Camper van parked above a red rock canyon at golden hour" fetchPriority="high" />
        <div className="w">
          <div className="k">Latest guide · {lead.cat?.name}</div>
          <h1 className={lead.title.length > 42 ? "long" : ""}><a href={`/guides/${lead.slug}/`}>{lead.title}</a></h1>
          <p>{lead.dek}</p>
          <div><a className="btn light" href={`/guides/${lead.slug}/`}>Read the guide →</a></div>
        </div>
      </section>}

      <section className="sec"><div className="w">
        <div className="sec-h"><h2>Gear by corner of the van</h2></div>
        <div className="cats">{categories.map(c => (
          <a key={c.slug} className="cat" href={`/category/${c.slug}/`}>
            <img src={c.image} alt="" loading="lazy" />
            <div><h3>{c.name}</h3><p>{c.dek}</p></div>
          </a>))}</div>
      </div></section>

      {rest.length > 0 && <section className="sec" style={{ paddingTop: 0 }}><div className="w">
        <div className="sec-h"><h2>New guides</h2></div>
        <div className="grid">
          <Card g={rest[0]} variant="big" />
          <div className="stack">{rest.slice(1, 4).map(g => <Card key={g.slug} g={g} variant="row" />)}</div>
        </div>
      </div></section>}

      {picks.length > 0 && <section className="sec" style={{ paddingTop: 0 }}><div className="w">
        <div className="sec-h"><h2>The short list</h2><span className="k">Top pick from every guide</span></div>
        <div className="strip">{picks.map((p, i) => (
          <a key={p.guide.slug} className="prod" href={`/guides/${p.guide.slug}/#pick-1`}>
            <ProductImage p={p} n={i + 1} />
            <div className="bf">{p.guide.cat?.name}</div>
            <h4>{p.name}</h4>
            <div className="pr">{p.price}</div>
          </a>))}</div>
      </div></section>}

      <section className="band"><div className="w">
        <h2>Only what earns its space.</h2>
        <div>
          <p>A van has no room for gear that only looks good online. Every guide here starts from what fits, survives washboard roads and works off-grid.</p>
          <p><a href="/about/" style={{ color: '#fff' }}>How we pick →</a></p>
        </div>
      </div></section>

      {rest.length > 4 && <section className="sec"><div className="w">
        <div className="sec-h"><h2>More guides</h2></div>
        <div className="list">{rest.slice(4, 13).map(g => <Card key={g.slug} g={g} />)}</div>
      </div></section>}
    </main>
  );
}
