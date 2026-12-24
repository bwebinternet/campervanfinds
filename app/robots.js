import { SITE } from '../lib/data';

export const dynamic = 'force-static';

export default function robots() {
  // While the site shows sample data, keep it out of search engines.
  if (SITE.sample) return { rules: [{ userAgent: '*', disallow: '/' }] };
  return { rules: [{ userAgent: '*', allow: '/' }], sitemap: `${SITE.url}/sitemap.xml` };
}
