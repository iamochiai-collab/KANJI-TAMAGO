// たまごが かえる 画面で、キャラが 文字や ボタンに かさならないか: node tools/test_hatch.js
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); let bad = 0, n = 0;
  for (const [w, h] of [[393, 734], [320, 480], [820, 1180], [844, 340]]) {
    const p = await b.newPage({ viewport: { width: w, height: h } }); await p.route(/^https?:/, (r) => r.abort());
    await p.goto('file://' + path.resolve('docs/index.html')); await p.waitForTimeout(300);
    for (const k of ['二', '山', '一', '警', '盟']) {
      await p.evaluate((k) => window.__KT.hatch(window.__KT.K.find((x) => x.k === k)), k); await p.waitForTimeout(3600);
      const r = await p.evaluate(() => { const q = (s) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); }; return { c: q('#hStage .chara img'), m: q('#hMsg'), b: q('#hOk') }; });
      n++; if (r.c[3] > r.m[1] || r.m[3] > r.b[1] || r.c[0] < 0 || r.c[1] < 0 || r.b[3] > h || Math.abs(r.c[0] + r.c[2] - w) > 3) { bad++; console.log('NG', w, h, k, JSON.stringify(r)); }
      if (k === '二') await p.screenshot({ path: `/tmp/hatch_${w}.png` });
      await p.click('#hOk');
    }
    await p.close();
  }
  console.log('画面', n, 'かさなり', bad); await b.close(); process.exit(bad ? 1 : 0);
})();
