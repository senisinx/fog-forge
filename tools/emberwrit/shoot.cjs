const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = __dirname;
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : 'text/html' }); r.end(d); }); });
srv.listen(8765, async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const shots = process.argv.slice(2);
  for (const s of shots) {
    const p = await b.newPage({ viewport: { width: 1600, height: 900 } });
    p.on('console', m => console.log(s, m.text())); p.on('pageerror', e => console.log(s, 'ERR', e.message));
    await p.goto(`http://localhost:8765/scene.html?shot=${s}`);
    await p.waitForFunction(() => document.title === 'done', null, { timeout: 120000 });
    await p.screenshot({ path: `out-${s}.png` });
    await p.close();
  }
  await b.close(); srv.close();
});
