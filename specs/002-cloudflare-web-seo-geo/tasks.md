# Tasks: RealPhone Lab Cloudflare Web Service (`web/`)

- [ ] W001 Scaffold `web/` Astro 5 static project + `wrangler.jsonc` (`realphone.r00m.ru` Cloudflare Workers Static Assets) + `@astrojs/sitemap`.
- [ ] W002 Generate `web/src/data/ruler.json`, real `web/public/demos/*.jpg` before/after samples (via Python `realphone` CLI!), and crisp `og-en.jpg` / `og-ru.jpg` (`1200×630`).
- [ ] W003 Implement design system (`global.css`), `seo.ts` (JSON-LD, `hreflang`, OG/Twitter), `BaseLayout.astro`, `Header.astro`, `Footer.astro`, `Breadcrumbs.astro`, `FaqList.astro`, `CompareSlider.astro`.
- [ ] W004 Implement browser-side `realphone-client.ts` + `LiveStudio.astro` (zero-upload audit + 6 live presets + draggable before/after + PNG/JPEG download).
- [ ] W005 Build all EN + RU routes (home, 2 tools, presets index + 6 presets, 3 use cases, light ruler guide, pricing, FAQ, privacy, credits, root `/`, `404.html`).
- [ ] W006 Author `robots.txt` (allow ALL AI crawlers), `llms.txt`, `llms-full.txt`, `_headers`, `_redirects`, `favicon.svg`, `site.webmanifest`.
- [ ] W007 Build + automated HTML/SEO/JSON-LD/link check + Chromium Playwright test + Lighthouse audit + visual screenshot review.
