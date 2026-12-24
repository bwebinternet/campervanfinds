import { Mail } from '../../lib/contact';

export const metadata = { title: 'Imprint', robots: { index: false } };

export default function Imprint() {
  return (
    <main className="prose"><div>
      <h1 style={{ fontSize: 48, marginBottom: 24 }}>Imprint</h1>
      <p><b>Information pursuant to § 5 DDG (German Digital Services Act)</b><br />
        b.web.de Internet Solutions UG (haftungsbeschränkt)<br />Stuntzstr. 2<br />81677 Munich<br />Germany</p>
      <p><b>Represented by the managing director</b><br />Karolin Bierbrauer</p>
      <p><b>Contact</b><br />Phone: +49 89 96118868<br />Email: <Mail /></p>
      <p><b>Commercial register</b><br />Registered at the Local Court (Amtsgericht) of Munich, HRB 198716</p>
      <p><b>VAT ID</b> pursuant to § 27a UStG<br />DE283221375</p>
      <p><b>Responsible for content pursuant to § 18 (2) MStV</b><br />Karolin Bierbrauer, Stuntzstr. 2, 81677 Munich, Germany</p>
      <p><b>Consumer dispute resolution</b><br />We are neither willing nor obliged to take part in dispute resolution proceedings before a consumer arbitration board.</p>
      <p><b>Note on content</b><br />Guides are compiled from manufacturer information, retailer listings and owner reviews and written in our own words. Prices and availability can change after publication. Some links are affiliate links; see our <a href="/disclosure/">affiliate disclosure</a>.</p>
    </div></main>
  );
}
