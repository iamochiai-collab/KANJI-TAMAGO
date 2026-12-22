// 全部の 漢字の たしかめ: node tools/test_all.js  (画面を 本当に うごかして、みる→よみ→なぞる→かく)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 780 } });
  const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.route(/^https?:/, (r) => r.abort());
  await p.goto('file://' + path.resolve('docs/index.html')); await p.waitForTimeout(300);
  for (let g = 1; g <= 6; g++) { await p.click(`#home .gt[data-g="${g}"]`); console.log(g, '年', await p.$$eval('#grid .tile', (e) => e.length), await p.$eval('#subT', (e) => e.textContent)); }
  // よみクイズ: 全部の 字で 3たく・正解 1つ・はみ出し なし
  const q = await p.evaluate(() => { const T = window.__KT, bad = []; let n = 0;
    for (const x of T.K) for (let r = 0; r < 3; r++) { T.openKanji(x.k, 'quiz'); n++;
      const c = [...document.querySelectorAll('.choice')].map((e) => e.dataset.c);
      const w = document.querySelector('.qword').getBoundingClientRect();
      if (c.length !== 3 || new Set(c).size !== 3) bad.push(x.k + ':' + c); 
      if (document.documentElement.scrollWidth > 391 || [...document.querySelectorAll('.choice')].some((e) => e.scrollWidth > e.clientWidth + 1)) bad.push('幅 ' + x.k + ':' + c); }
    for (const x of T.K) for (const m of ['see', 'test']) { T.openKanji(x.k, m); if (document.documentElement.scrollWidth > 391) bad.push('幅 ' + m + x.k); }
    return { n, bad: bad.length, ex: bad.slice(0, 20) }; });
  console.log('クイズ', JSON.stringify(q));
  // かくテスト: 全部の 字を 正しい 線(すこし ずらす)で 書いて ごうかく
  const t = await p.evaluate(() => { const T = window.__KT, ng = [];
    for (const x of T.K) { T.openKanji(x.k, 'test'); const cv = document.getElementById('bCv'), r = cv.getBoundingClientRect(); cv.setPointerCapture = () => {};
      const ev = (t, q) => cv['onpointer' + t]({ preventDefault() {}, pointerId: 1, clientX: r.left + (q[0] + 2) / 109 * r.width, clientY: r.top + (q[1] - 2) / 109 * r.height });
      for (const s of T.refPts(x)) { ev('down', s[0]); s.slice(1).forEach((q) => ev('move', q)); ev('up', s[0]); }
      if (!/パーフェクト/.test(document.getElementById('bMsg').textContent)) ng.push(x.k + document.getElementById('bMsg').textContent); }
    return { ng: ng.length, ex: ng.slice(0, 20), pass: Object.values(T.SAVE()).filter((v) => v.pass).length }; });
  console.log('かく', JSON.stringify(t));
  await p.waitForTimeout(4000); await p.evaluate(() => document.getElementById('hOk').click());
  await p.evaluate(() => { localStorage.setItem('kanjiTamago.g1.v1', JSON.stringify({ 議: { pass: '2026-12-23' }, 熊: { pass: '2026-12-23' }, 一: { pass: '2026-12-23' } })); localStorage.setItem('kanjiTamago.grade', '4'); });
  await p.reload(); await p.waitForTimeout(400); await p.screenshot({ path: '/tmp/ka_home.png' });
  await p.click('#bZukan'); await p.waitForTimeout(300); await p.screenshot({ path: '/tmp/ka_zukan.png' });
  await p.evaluate(() => window.__KT.openKanji('臓', 'see')); await p.waitForTimeout(3000); await p.screenshot({ path: '/tmp/ka_see.png', fullPage: true });
  await p.evaluate(() => window.__KT.openKanji('展', 'test')); await p.waitForTimeout(300); await p.screenshot({ path: '/tmp/ka_test.png' });
  console.log('エラー', errs); await b.close();
})();
