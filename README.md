# Campervan Finds

Outdoor-Magazin mit Kaufberatungen für Campervan- und Vanlife-Ausrüstung (USA, Englisch), campervanfinds.com.

## Aufbau
- `data/site.json` – Kategorien und Guides (mit Produkten). Wird von der Pipeline geschrieben.
- `app/` – Seiten (Next.js, statischer Export): Startseite, `/guides/[slug]/`, `/category/[slug]/`, About, Disclosure, Imprint, Privacy
- `public/img/` – Kategoriefotos, Titelfotos der Guides (`guides/`) und Produktfotos (`products/`)
- `pipeline/topics.json` – Themen-Warteschlange (30 Guides vorbereitet, einfach erweitern)
- `pipeline/build_guide.py` – Claude plant den Guide, SerpAPI liefert echte Produkte + Händler-Links, Claude schreibt die Texte
- `pipeline/make_images.py` – Titelfotos über Higgsfield; `fix_images.py` nimmt sonst das Kategoriefoto
- `.github/workflows/inhalte.yml` – Mo/Mi/Fr je ein neuer Guide

Solange `site.sample` auf `true` steht, zeigt die Seite Beispiel-Guides mit Hinweisbanner und sperrt Suchmaschinen aus.
Der erste echte Lauf löscht die Beispiele.

## Cloudflare Workers (Workers Builds, verbunden mit GitHub)
- Build `npx next build`, Deploy `npx wrangler deploy`
- Build-Variablen: `NODE_VERSION=22`, `CONTACT_EMAIL`

## GitHub-Secrets
`ANTHROPIC_API_KEY`, `SERPAPI_KEY`, `HF_API_KEY`
