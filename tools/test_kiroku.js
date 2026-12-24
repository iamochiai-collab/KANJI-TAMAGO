// きろくの ほぞん・ひっこし・もどす の たしかめ: node tools/test_kiroku.js(jsqr・pngjs が あれば QRコードも よむ)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const assert = require('assert');
let jsQR, PNG; try { jsQR = require('jsqr'); jsQR = jsQR.default || jsQR; PNG = require('pngjs').PNG; } catch (e) { console.log('jsqr なし: QRコードは よまない'); }
const U = 'file://' + path.resolve('docs/index.html');
(async () => {
  const b = await chromium.launch(); const errs = [];
  const open = async (url, o) => { const c = await b.newContext(Object.assign({ viewport: { width: 390, height: 844 }, acceptDownloads: true, deviceScaleFactor: 3 }, o)); const p = await c.newPage(); p.on('pageerror', (e) => errs.push(e.message)); await p.route(/^https?:/, (r) => r.abort()); await p.goto(url || U); await p.waitForTimeout(400); return p; };
  const p = await open();
  // コード: でたらめな きろく 200とおりが もとに もどるか
  const r = await p.evaluate(() => {
    const T = window.__KT; let bad = 0, max = 0; const S = (o) => JSON.stringify(Object.keys(o).sort().map((k) => [k, ['see', 'quiz', 'trace', 'test', 'pass', 'weak'].map((s) => o[k][s] || 0)]));
    const cut = (o) => { const q = JSON.parse(S(o)); q.forEach((x) => { x[1][4] = x[1][4] ? 1 : 0; }); return JSON.stringify(q); };
    for (let n = 0; n < 200; n++) {
      const o = {}, rate = Math.random(), nd = 1 + Math.floor(Math.random() * (n % 2 ? 5 : 120));
      for (const x of T.K) { if (Math.random() > rate) continue; const q = {}; for (const s of ['see', 'quiz', 'trace']) if (Math.random() < .8) q[s] = 1;
        if (Math.random() < .6) { q.pass = new Date(Date.UTC(2026, 11, 20 + Math.floor(Math.random() * nd))).toISOString().slice(0, 10); q.test = 1; } if (Math.random() < .2) q.weak = 1; if (Object.keys(q).length) o[x.k] = q; }
      const c = T.toCode(o), d = T.fromCode(c); max = Math.max(max, c.length);
      if (!d || S(d) !== S(o) || cut(T.fromCode(T.toCode(o, true))) !== cut(o)) bad++;
      if (T.fromCode(c.slice(0, 40) + (c[40] === 'x' ? 'y' : 'x') + c.slice(41))) bad++;       // 1字 ちがうと よまない
    }
    return { bad, max };
  });
  console.log('コード', r); assert.equal(r.bad, 0);
  const setN = (pg, f) => pg.evaluate((f) => { const T = window.__KT, o = {}; T.K.forEach((x, i) => { if (f === 'all' || i % f === 0) o[x.k] = { see: 1, quiz: 1, trace: i % 3 ? 1 : 0, test: 1, pass: `2027-0${1 + i % 9}-1${i % 10}`, weak: i % 4 ? 0 : 1 }; }); T.setSave(o); }, f);
  const cnt = (pg) => pg.evaluate(() => Object.values(window.__KT.SAVE()).filter((x) => x.pass).length);
  // QRコード → べつの 端末
  for (const f of [40, 3, 'all']) {
    await setN(p, f); await p.click('#bKiroku'); await p.click('#krQr'); await p.waitForTimeout(200);
    const png = await (await p.$('#krQrBox svg')).screenshot({ path: `/tmp/kr_qr_${f}.png` });
    if (jsQR) { const im = PNG.sync.read(png), q = jsQR(new Uint8ClampedArray(im.data), im.width, im.height); assert(q, 'QR よめない ' + f);
      const p2 = await open(U + '#k=' + q.data.split('#k=')[1]); await p2.click('#krOk'); assert.equal(await cnt(p2), await cnt(p)); assert(!p2.url().includes('#k=')); console.log('QR', f, q.version, '型', q.data.length, '字', await cnt(p2), '体'); await p2.context().close(); }
    await p.click('#krX');
  }
  // ファイル
  await setN(p, 5); await p.click('#bKiroku'); await p.fill('#krName', 'さくら 3/1'); await p.screenshot({ path: '/tmp/kr1.png' });
  const [dl] = await Promise.all([p.waitForEvent('download'), p.click('#krSave')]); console.log('ファイル', dl.suggestedFilename()); await dl.saveAs('/tmp/kr.txt');
  const p3 = await open(); await setN(p3, 7); const a = await cnt(p3); await p3.click('#bKiroku'); await p3.setInputFiles('#krFile', '/tmp/kr.txt'); await p3.waitForTimeout(200); await p3.screenshot({ path: '/tmp/kr2.png' });
  await p3.click('#krM'); const m = await cnt(p3); assert(m > a && m > await cnt(p)); await p3.reload(); await p3.waitForTimeout(300); assert.equal(await cnt(p3), m);
  await p3.click('#bKiroku'); await p3.setInputFiles('#krFile', '/tmp/kr.txt'); await p3.waitForTimeout(200); await p3.click('#krR'); assert.equal(await cnt(p3), m); await p3.click('#krR'); assert.equal(await cnt(p3), await cnt(p));
  assert.equal(await p3.evaluate(() => JSON.stringify(window.__KT.SAVE())), await p.evaluate((s) => JSON.stringify(window.__KT.fromText(s)), fs.readFileSync('/tmp/kr.txt', 'utf8')));
  // ちがう ファイル・へんな コードでは かわらない
  fs.writeFileSync('/tmp/kr_ng.txt', '{"a":1}'); await p3.click('#bKiroku'); await p3.setInputFiles('#krFile', '/tmp/kr_ng.txt'); await p3.waitForTimeout(200); assert.equal(await cnt(p3), await cnt(p));
  await p3.click('#krPaste'); await p3.fill('#krCode', 'Axxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'); await p3.click('#krRead'); assert.equal(await cnt(p3), await cnt(p));
  const code = await p.evaluate(() => window.__KT.toCode(window.__KT.SAVE())); await p3.fill('#krCode', code); await p3.click('#krRead'); await p3.click('#krM');
  console.log('エラー', errs); assert.equal(errs.length, 0); console.log('OK'); await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
