import { Mail } from '../../lib/contact';

export const metadata = { title: 'Privacy policy', robots: { index: false } };

// Update the date and add sections whenever a service is added (e.g. AdSense, newsletter).
const AS_OF = 'December 24, 2026';
const H = ({ children }) => <h2>{children}</h2>;

export default function Privacy() {
  return (
    <main className="prose"><div>
      <h1 style={{ fontSize: 48, marginBottom: 8 }}>Privacy policy</h1>
      <p className="soft">As of {AS_OF}</p>
      <H>1. Controller</H>
      <p>b.web.de Internet Solutions UG (haftungsbeschränkt), managing director: Karolin Bierbrauer, Stuntzstr. 2, 81677 Munich, Germany. Phone +49 89 96118868, email <Mail />.</p>
      <H>2. Summary</H>
      <p>This website sets no cookies and stores nothing in your browser. It contains affiliate links but no embedded advertising. For anonymous audience measurement we use Cloudflare Web Analytics, which works without cookies or re-identification. Fonts are served from our own server. When you open a page, technically necessary data is processed by our hosting provider.</p>
      <H>3. Hosting and delivery via Cloudflare</H>
      <p>This website is delivered through the Cloudflare platform (Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA). When you request a page, Cloudflare processes technically necessary connection data, in particular your IP address, date and time of the request, the requested address, browser type and operating system. This is required to deliver the website and protect it against attacks and abuse. The legal basis is Art. 6(1)(f) GDPR; our legitimate interest is the secure, fast and reliable provision of the website. A data processing agreement under Art. 28 GDPR is in place with Cloudflare. Processing in the USA is possible; Cloudflare is certified under the EU-U.S. Data Privacy Framework and EU Standard Contractual Clauses have also been agreed. More: <a href="https://www.cloudflare.com/privacypolicy/" rel="noopener">cloudflare.com/privacypolicy</a>.</p>
      <H>4. Audience measurement with Cloudflare Web Analytics</H>
      <p>To see which pages are read, we use Cloudflare Web Analytics (provider see section 3). Aggregated data such as the page visited, referring website, country, browser, device type and loading time is recorded. Cloudflare Web Analytics sets no cookies, stores nothing on your device, does not fingerprint your device and does not track you across websites. Your IP address is not stored for this analysis. We only see totals, not individual visitors. The legal basis is Art. 6(1)(f) GDPR; our legitimate interest is improving our service based on usage. Consent under § 25 TDDDG is not required because no information is stored on or read from your device.</p>
      <H>5. Fonts</H>
      <p>All fonts are hosted on our own server. No connection is made to Google or other font providers when a page loads.</p>
      <H>6. Links to retailers (affiliate links)</H>
      <p>Our guides link to retailers such as Amazon. Some of these links are affiliate links: when you click one, the retailer can record that you came from our website, usually with a cookie set by the retailer on its own website. If you buy something, we may receive a commission; there is no extra cost to you. We do not receive any personal data about you or your purchase, only aggregated commission reports. The retailer is responsible for its own data processing; for Amazon see <a href="https://www.amazon.com/gp/help/customer/display.html?nodeId=468496" rel="noopener">amazon.com/privacy</a>. The legal basis is Art. 6(1)(f) GDPR; our legitimate interest is financing this website.</p>
      <H>7. Contact by email</H>
      <p>If you email us, we process your details to answer your request (Art. 6(1)(b) or (f) GDPR) and delete them once they are no longer needed and no statutory retention periods apply.</p>
      <H>8. Encryption</H>
      <p>The connection to this website is encrypted using TLS, recognisable by “https://” and the lock icon in the address bar.</p>
      <H>9. Your rights</H>
      <p>You have the right of access (Art. 15 GDPR), rectification (Art. 16), erasure (Art. 17), restriction of processing (Art. 18), data portability (Art. 20) and to object to processing based on legitimate interests (Art. 21). You may withdraw consent at any time with effect for the future. Please contact us at the address above. You may also lodge a complaint with a supervisory authority; ours is the Bavarian State Office for Data Protection Supervision (BayLDA), Promenade 18, 91522 Ansbach, Germany, <a href="https://www.lda.bayern.de" rel="noopener">lda.bayern.de</a>.</p>
      <H>10. Changes</H>
      <p>We update this policy when the website or the services we use change. The version published here applies.</p>
    </div></main>
  );
}
