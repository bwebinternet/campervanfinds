// RSS feeds for Pinterest ("Auto-publish from RSS"), one feed per Pinterest board.
// Each item is one pin: a 2:3 image from public/pins/, title, description, link to the guide.
import fs from 'fs';
import path from 'path';
import { guides, SITE } from '../../../../lib/data';

export const dynamic = 'force-static';

// feed name → which guides and which pins go into it
export const BOARDS = {
  'power-solar': { cat: 'power-solar', title: 'Van Power & Solar' },
  'van-kitchen': { cat: 'van-kitchen', title: 'Van Kitchen Gear' },
  sleep: { cat: 'sleep', title: 'Sleep in Your Van' },
  'outdoor-living': { cat: 'outdoor-living', title: 'Outdoor Living Van Life' },
  storage: { cat: 'storage', title: 'Van Storage Ideas' },
  inspiration: { cat: null, title: 'Van Life Inspiration' },
};

export function generateStaticParams() {
  return Object.keys(BOARDS).map(b => ({ board: `${b}.xml` }));
}

const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const exists = p => fs.existsSync(path.join(process.cwd(), 'public', p));

function pinsFor(g, inspiration) {
  const base = `${SITE.url}/guides/${g.slug}/`;
  const link = c => `${base}?utm_source=pinterest&utm_medium=social&utm_campaign=${g.slug}${c ? `&utm_content=${c}` : ''}`;
  if (inspiration) {
    return [[`/pins/${g.slug}/v0.jpg`, g.title, `${g.dek} Van life gear guide from Campervan Finds.`, link('photo')]];
  }
  const out = [[`/pins/${g.slug}/p0.jpg`, g.title, `${g.dek} ${g.picks.length} picks for small-space living.`, link('guide')]];
  g.picks.forEach((p, i) => {
    const best = p.best_for ? `${p.best_for}: ` : '';
    out.push([`/pins/${g.slug}/p${i + 1}.jpg`, `${best}${p.name}`.slice(0, 100),
      `${best}${p.name}. Why it earns its space in a van, plus how to choose: ${g.title}.`, link(`pick${i + 1}`)]);
  });
  return out;
}

export async function GET(_req, { params }) {
  const { board } = await params;
  const key = board.replace(/\.xml$/, '');
  const b = BOARDS[key];
  const items = [];
  for (const g of b ? guides.filter(g => b.cat === null || g.category === b.cat) : []) {
    const date = new Date(`${g.date}T12:00:00Z`).toUTCString();
    for (const [pin, title, desc, link] of pinsFor(g, b.cat === null)) {
      if (!exists(pin)) continue;
      const url = SITE.url + pin;
      items.push(`<item><title>${esc(title)}</title><link>${esc(link)}</link><guid isPermaLink="false">${esc(url)}</guid>` +
        `<description>${esc(desc.trim())}</description><pubDate>${date}</pubDate>` +
        `<enclosure url="${esc(url)}" type="image/jpeg" length="0"/><media:content url="${esc(url)}" medium="image" type="image/jpeg"/></item>`);
    }
  }
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>
<title>Campervan Finds – ${esc(b ? b.title : key)}</title><link>${SITE.url}/</link>
<description>Van life gear guides: gear that earns its space in a van</description><language>en-us</language>
${items.join('\n')}
</channel></rss>`;
  return new Response(xml, { headers: { 'content-type': 'application/rss+xml; charset=utf-8' } });
}
