import site from '../data/site.json';

export const SITE = site.site;
export const categories = site.categories;
export const catMap = Object.fromEntries(categories.map(c => [c.slug, c]));
export const guides = [...site.guides].sort((a, b) => b.date.localeCompare(a.date)).map(g => ({ ...g, cat: catMap[g.category] }));
export const guideMap = Object.fromEntries(guides.map(g => [g.slug, g]));
export const guidesIn = slug => guides.filter(g => g.category === slug);
// Every pick across all guides, newest guide first (for "The short list")
export const allPicks = guides.flatMap(g => g.picks.map((p, i) => ({ ...p, guide: g, n: i + 1 })));
