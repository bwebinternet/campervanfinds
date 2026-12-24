import { Mail } from '../../lib/contact';

export const metadata = { title: 'How we pick', description: 'How Campervan Finds chooses the gear in its guides.' };

export default function About() {
  return (
    <main className="prose">
      <div className="k">About</div>
      <h1>Only what earns its space</h1>
      <p>Campervan Finds is a small magazine about gear for life in a van: power, kitchen, sleep, storage and the space outside the sliding door. In a van every item has to justify the room it takes, so that is the question behind every guide.</p>
      <h2>How we pick</h2>
      <p>Each guide starts with a real problem on the road – cold nights, a dead battery, a cramped galley. We look at products that are widely available in the US, compare what they offer for their size, weight and price, and favour gear with a long record of good owner reviews. Each pick says who it is for, not just that it exists.</p>
      <h2>What we don't do</h2>
      <p>Brands cannot pay to be included. We do not invent test results; where a figure comes from the maker, we say so. Prices change often, so we always link to the current offer.</p>
      <h2>Who is behind it</h2>
      <p>Campervan Finds is published by b.web.de Internet Solutions UG in Munich, Germany. Corrections and tips: <Mail />.</p>
    </main>
  );
}
