import { SITE, guides, categories } from '../lib/data';

export const dynamic = 'force-static';

export default function sitemap() {
  const u = p => `${SITE.url}${p}`;
  return [
    { url: u('/'), changeFrequency: 'daily', priority: 1 },
    ...categories.map(c => ({ url: u(`/category/${c.slug}/`), changeFrequency: 'weekly', priority: 0.8 })),
    ...guides.map(g => ({ url: u(`/guides/${g.slug}/`), lastModified: g.date, changeFrequency: 'monthly', priority: 0.9 })),
    { url: u('/about/'), changeFrequency: 'monthly', priority: 0.3 },
  ];
}
