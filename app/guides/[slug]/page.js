import Card from '../../../components/Card';
import ProductImage from '../../../components/ProductImage';
import { guides, guideMap, guidesIn, SITE } from '../../../lib/data';
import { date } from '../../../lib/format';

export const dynamicParams = false;
export const generateStaticParams = () => guides.map(g => ({ slug: g.slug }));

export async function generateMetadata({ params }) {
  const { slug } = await params; const g = guideMap[slug];
  return { title: g.title, description: g.dek, alternates: { canonical: `/guides/${g.slug}/` },
    openGraph: { images: [g.image], type: 'article' } };
}

export default async function Guide({ params }) {
  const { slug } = await params; const g = guideMap[slug];
  const more = guidesIn(g.category).filter(x => x.slug !== g.slug).slice(0, 3);
  const ld = { '@context': 'https://schema.org', '@type': 'Article', headline: g.title, description: g.dek, datePublished: g.date,
    image: `${SITE.url}${g.image}`, publisher: { '@type': 'Organization', name: 'Campervan Finds' },
    mainEntity: { '@type': 'ItemList', itemListElement: g.picks.map((p, i) => ({ '@type': 'ListItem', position: i + 1, name: p.name })) } };
  return (
    <main>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(ld) }} />
      <section className="ghero">
        <img src={g.image} alt={g.image_alt || ''} fetchPriority="high" />
        <div className="w">
          <div className="k"><a href={`/category/${g.category}/`} style={{ textDecoration: 'none' }}>{g.cat?.name}</a> · {g.picks.length} picks</div>
          <h1 className={g.title.length > 42 ? "long" : ""}>{g.title}</h1>
          <p>{g.dek}</p>
        </div>
      </section>
      <div className="article">
        <p className="disc">We pick products on our own; when you buy through links on this page we may earn a commission at no extra cost to you. Prices as of {date(g.date)} and can change.</p>
        <div className="intro">{g.intro.map((p, i) => <p key={i}>{p}</p>)}</div>
        <div className="meta">Published {date(g.date)}</div>
      </div>
      <div className="picks" style={{ marginTop: 40 }}>
        {g.picks.map((p, i) => (
          <article key={i} id={`pick-${i + 1}`} className="pick">
            <ProductImage p={p} n={i + 1} big />
            <div>
              <div className="bf">{p.best_for}</div>
              <h2>{p.name}</h2>
              <div className="by">{[p.brand, p.merchant && `at ${p.merchant}`].filter(Boolean).join(' · ')}</div>
              <p>{p.why}</p>
              <div className="buy">
                {p.price && <span className="price">{p.price}</span>}
                <a className="btn" href={p.url} rel="sponsored nofollow noopener" target="_blank">Check price{p.merchant ? ` at ${p.merchant}` : ''} →</a>
              </div>
            </div>
          </article>))}
      </div>
      {more.length > 0 && <section className="sec"><div className="w">
        <div className="sec-h"><h2>More {g.cat?.name}</h2><a href={`/category/${g.category}/`}>All guides →</a></div>
        <div className="list">{more.map(x => <Card key={x.slug} g={x} />)}</div>
      </div></section>}
    </main>
  );
}
