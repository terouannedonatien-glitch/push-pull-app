// Parcourt toute l'app dans un navigateur et échoue à la moindre erreur JavaScript.
// Usage : node tests/smoke.js <dossier docs> [dossier captures]
const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const DOCS = path.resolve(process.argv[2] || 'docs');
const SHOTS = process.argv[3] ? path.resolve(process.argv[3]) : null;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.png': 'image/png', '.woff2': 'font/woff2' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(DOCS, p);
  if (!f.startsWith(DOCS) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
});
(async () => {
  await new Promise(r => server.listen(0, r));
  const url = 'http://localhost:' + server.address().port + '/';
  const b = await chromium.launch();
  const errors = [];
  const runs = [
    { name: 'ipad-light', dev: devices['iPad Pro 11'], scheme: 'light' },
    { name: 'ipad-dark', dev: devices['iPad Pro 11'], scheme: 'dark' },
    { name: 'iphone-dark', dev: devices['iPhone 15 Pro'], scheme: 'dark' },
    { name: 'iphone-light', dev: devices['iPhone 15 Pro'], scheme: 'light' },
    { name: 'ipad-land-dark', dev: devices['iPad Pro 11 landscape'], scheme: 'dark' },
  ];
  for (const run of runs) {
    const ctx = await b.newContext({ ...run.dev, colorScheme: run.scheme, deviceScaleFactor: SHOTS ? 2 : 1, serviceWorkers: 'block' });
    const p = await ctx.newPage();
    p.on('pageerror', e => errors.push(run.name + ' : ' + e.message));
    p.on('console', m => { if (m.type() === 'error') errors.push(run.name + ' console : ' + m.text()); });
    await p.goto(url, { waitUntil: 'networkidle' });
    await p.waitForTimeout(400);
    const shot = async (n, full) => { if (SHOTS) await p.screenshot({ path: path.join(SHOTS, run.name + '-' + n + '.png'), fullPage: !!full }); };
    const nav = async (label) => { await p.locator('button.nb:visible', { hasText: label }).first().click(); await p.waitForTimeout(300); };
    const len = await p.evaluate(() => document.body.innerText.length);
    if (len < 500) errors.push(run.name + ' : page quasi vide (' + len + ' caractères)');
    await shot('1-seance');
    await nav('Progression'); await shot('2-progression');
    if (run.name === 'ipad-dark' || run.name === 'iphone-dark') await shot('2b-progression-full', true);
    await p.locator('button.ocard').first().click(); await p.waitForTimeout(400); await shot('3-exercice');
    if (run.name === 'ipad-dark' || run.name === 'iphone-dark' || run.name === 'ipad-light') await shot('3b-exercice-full', true);
    const svg = p.locator('.mc-plot svg').first();
    const bb = await svg.boundingBox();
    if (bb) { await p.mouse.move(bb.x + bb.width * 0.8, bb.y + bb.height * 0.5); await p.waitForTimeout(200); await shot('3c-tooltip'); }
    await p.locator('.seg button', { hasText: 'Carnet' }).click(); await p.waitForTimeout(300); await shot('4-carnet');
    await nav('Bilan'); await shot('5a-bilan-mois');
    if (run.name === 'ipad-dark' || run.name === 'iphone-dark' || run.name === 'iphone-light') await shot('5a-bilan-mois-full', true);
    await p.locator('.bl-bar').first().click(); await p.waitForTimeout(200);
    await p.locator('.bl .seg button', { hasText: 'Semaine' }).click(); await p.waitForTimeout(300); await shot('5b-bilan-semaine');
    if (run.name === 'iphone-dark' || run.name === 'ipad-light') await shot('5b-bilan-semaine-full', true);
    await p.locator('.bl-step').first().click(); await p.waitForTimeout(200);
    await p.locator('.bl .seg button', { hasText: 'Depuis le début' }).click(); await p.waitForTimeout(300); await shot('5c-bilan-total');
    if (run.name === 'iphone-dark' || run.name === 'ipad-land-dark') await shot('5c-bilan-total-full', true);
    for (const t of ['Durée', 'Volume', 'Séries', 'Reps']) { await p.locator('.bl-tabs button', { hasText: t }).click(); await p.waitForTimeout(120); }
    await p.locator('.bl-bar').nth(3).click(); await p.waitForTimeout(250);
    await p.locator('.bl .seg button', { hasText: 'Mois' }).click(); await p.waitForTimeout(250);
    const day = p.locator('button.bl-d.on').first(); if (await day.count()) { await day.click(); await p.waitForTimeout(300); }
    await nav('Corps'); await shot('5-corps');
    if (run.name === 'ipad-dark') await shot('5b-corps-full', true);
    await nav('Guide'); await shot('6-guide');
    await p.locator('.seg button', { hasText: 'Méthode' }).click(); await p.waitForTimeout(200);
    await p.locator('details.sec summary').first().click(); await p.waitForTimeout(200); await shot('7-methode');
    await p.locator('.seg button', { hasText: 'Technique' }).click(); await p.waitForTimeout(200); await shot('8-technique');
    await nav('Séance');
    await p.locator('button[aria-label="Réglages"]:visible, .side button.nb:has-text("Réglages"):visible').first().click(); await p.waitForTimeout(400); await shot('9-reglages');
    await ctx.close();
  }
  await b.close(); server.close();
  if (errors.length) { console.error('ÉCHEC\n' + errors.join('\n')); process.exit(1); }
  console.log('OK : toutes les vues s\'affichent sans erreur (' + runs.length + ' appareils)');
})().catch(e => { console.error('ÉCHEC ' + e.message); server.close(); process.exit(1); });
