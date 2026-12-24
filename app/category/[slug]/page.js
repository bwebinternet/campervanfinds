import Card from '../../../components/Card';
import { categories, catMap, guidesIn } from '../../../lib/data';

export const dynamicParams = false;
export const generateStaticParams = () => categories.map(c => ({ slug: c.slug }));

export async function generateMetadata({ params }) {
  const { slug } = await params; const c = catMap[slug];
  return { title: `${c.name} for campervans`, description: `${c.dek} Campervan ${c.name.toLowerCase()} guides with clear picks.`, alternates: { canonical: `/category/${slug}/` } };
}

export default async function Category({ params }) {
  const { slug } = await params; const c = catMap[slug]; const gs = guidesIn(slug);
  return (
    <main>
      <section className="chead"><img src={c.image} alt="" /><div className="w">
        <div className="k" style={{ color: '#fff' }}>{gs.length} guide{gs.length === 1 ? '' : 's'}</div>
        <h1>{c.name}</h1><p>{c.dek}</p>
      </div></section>
      <section className="sec"><div className="w">
        {gs.length ? <div className="list">{gs.map(g => <Card key={g.slug} g={g} />)}</div> : <p>First guides are on the way.</p>}
      </div></section>
    </main>
  );
}
