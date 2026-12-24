// Contact address for imprint, privacy and about pages.
// Set it as a build variable in Cloudflare (Workers Builds → Variables): CONTACT_EMAIL
export const CONTACT_EMAIL = process.env.CONTACT_EMAIL || 'contact-address-missing';
export const Mail = () => <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>;
