// Fonts are self-hosted (no connection to Google Fonts)
import '@fontsource-variable/archivo/wdth.css';
import '@fontsource-variable/literata/opsz.css';
import '@fontsource-variable/literata/opsz-italic.css';
import './globals.css';
import { SITE, categories } from '../lib/data';

export const metadata = {
  metadataBase: new URL(SITE.url),
  title: { default: 'Campervan Finds – gear that earns its space in a van', template: '%s | Campervan Finds' },
  description: 'Hand-picked campervan and RV gear for power, kitchen, sleep, storage and life outside the van – guides with clear picks and honest notes.',
  openGraph: { siteName: 'Campervan Finds', locale: 'en_US', type: 'website' },
  twitter: { card: 'summary_large_image' },
  other: { 'p:domain_verify': 'ef9db280be29a801b9822761239e7760' },
};

const Logo = () => <a className="logo" href="/">Campervan<span>/</span>Finds</a>;

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        {SITE.sample && <div className="sample">Preview with sample guides – products shown are placeholders.</div>}
        <header className="top"><div className="w">
          <Logo />
          <nav>{categories.map(c => <a key={c.slug} href={`/category/${c.slug}/`}>{c.name}</a>)}</nav>
        </div></header>
        <nav className="mnav">{categories.map(c => <a key={c.slug} href={`/category/${c.slug}/`}>{c.name}</a>)}</nav>
        {children}
        <footer className="foot"><div className="w">
          <div><Logo /><p>Gear guides for life in a campervan, written for people who would rather be outside than shopping.</p></div>
          <div><b>Guides</b>{categories.map(c => <a key={c.slug} href={`/category/${c.slug}/`}>{c.name}</a>)}</div>
          <div><b>About</b><a href="/about/">How we pick</a><a href="/disclosure/">Affiliate disclosure</a></div>
          <div><b>Legal</b><a href="/imprint/">Imprint</a><a href="/privacy/">Privacy</a></div>
          <p className="fine">As an Amazon Associate we earn from qualifying purchases. Some links on this site are affiliate links; prices can change after publication.</p>
        </div></footer>
      </body>
    </html>
  );
}
