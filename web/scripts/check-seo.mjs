#!/usr/bin/env node
/**
 * Automated SEO, GEO, hreflang, JSON-LD, and internal-link checker for built Astro dist/.
 */
import fs from 'node:fs';
import path from 'node:path';

const distDir = path.resolve('dist');
if (!fs.existsSync(distDir)) {
  console.error('ERROR: dist/ not found. Run `npm run build` first.');
  process.exit(1);
}

function walk(dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walk(full));
    else out.push(full);
  }
  return out;
}

const errors = [];
const htmlFiles = walk(distDir).filter((f) => f.endsWith('.html'));
if (htmlFiles.length === 0) {
  errors.push('No HTML files found in dist/');
}

for (const file of htmlFiles) {
  const rel = path.relative(distDir, file).replace(/\\/g, '/');
  const html = fs.readFileSync(file, 'utf8');

  if (!/<title>[^<]+<\/title>/i.test(html)) errors.push(`${rel}: missing <title>`);
  if (!/<meta[^>]+name="description"[^>]+content="[^"]+"/i.test(html)) errors.push(`${rel}: missing meta description`);
  const h1Count = (html.match(/<h1[\s>]/gi) || []).length;
  if (h1Count !== 1) errors.push(`${rel}: expected 1 <h1>, found ${h1Count}`);

  const isAppRoute = rel === 'tma/index.html' || rel === 'tour/index.html';
  if (rel !== '404.html' && !isAppRoute) {
    if (!/<link[^>]+rel="canonical"[^>]+href="https?:\/\/[^"]+"/i.test(html)) errors.push(`${rel}: missing canonical`);
    for (const lang of ['en', 'ru', 'x-default']) {
      if (!new RegExp(`hreflang="${lang}"`, 'i').test(html)) {
        errors.push(`${rel}: missing hreflang="${lang}"`);
      }
    }
  }

  // Validate JSON-LD blocks
  const ldRegex = /<script[^>]+type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/gi;
  let m;
  let ldCount = 0;
  while ((m = ldRegex.exec(html)) !== null) {
    ldCount++;
    try {
      JSON.parse(m[1]);
    } catch (err) {
      errors.push(`${rel}: invalid JSON-LD block #${ldCount}: ${err.message}`);
    }
  }
  if (ldCount === 0 && !isAppRoute) errors.push(`${rel}: missing JSON-LD structured data`);

  // Verify internal href/src targets exist in dist/
  const refRegex = /(?:href|src)="(\/[^"#?]*)"/gi;
  while ((m = refRegex.exec(html)) !== null) {
    const ref = m[1];
    if (ref.startsWith('//')) continue;
    const targetPath = path.join(distDir, ref.replace(/^\//, ''));
    const asIndex = path.join(targetPath, 'index.html');
    if (!fs.existsSync(targetPath) && !fs.existsSync(asIndex)) {
      errors.push(`${rel}: broken internal link/asset "${ref}"`);
    }
  }
}

for (const required of ['robots.txt', 'llms.txt', 'llms-full.txt', 'sitemap-index.xml', 'favicon.svg', 'site.webmanifest', '404.html', '_headers', '_redirects', 'og-en.jpg', 'og-ru.jpg']) {
  if (!fs.existsSync(path.join(distDir, required))) {
    errors.push(`dist/${required}: missing required SEO/GEO file`);
  }
}

if (errors.length > 0) {
  console.error(`SEO/GEO check FAILED (${errors.length} issue(s)):`);
  for (const e of errors) console.error(' - ' + e);
  process.exit(1);
}

console.log(`SEO/GEO check PASSED: ${htmlFiles.length} HTML pages, hreflang, JSON-LD, links, robots.txt, llms.txt, sitemap verified.`);
