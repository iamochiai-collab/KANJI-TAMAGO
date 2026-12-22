// うごきの たしかめ: node tools/test.js
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 820, height: 1180 }, hasTouch: false });
  const errs = []; p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.resolve('docs/index.html')); await p.waitForTimeout(300);
  // 判定: 正しい 画は ok、ずらした 画・逆むきは ng
  const jr = await p.evaluate(() => {
    const T = window.__KT; let okFail = [], badPass = 0, revPass = 0, n = 0;
    for (const x of T.K) { const P = T.refPts(x);
      P.forEach((s, i) => { n++;
        const wob = s.map(([a, c], j) => [a + Math.sin(j / 5) * 3 + 2, c + Math.cos(j / 5) * 3 - 2 + (j % 2 ? 0.8 : -0.8)]);
        if (!T.judge(wob, s, 13).ok) okFail.push(x.k + (i + 1));
        const far = s.map(([a, c]) => [a + 30, c + 25]); if (T.judge(far, s, 19).ok) badPass++;
        if (s.length > 3) { const rv = s.slice().reverse(); const r = T.judge(rv, s, 19); if (r.ok) revPass++; }
      }); }
    return { n, okFail: okFail.length, okFailEx: okFail.slice(0, 10), badPass, revPass };
  });
  console.log('判定', JSON.stringify(jr));
  // 画面: 山 を ひらいて、なぞる・かくテストを 正しく 書く
  await p.click('.tile[data-k="山"]'); await p.waitForTimeout(400);
  await p.click('.step[data-s="quiz"]');
  for (let q = 0; q < 3; q++) {
    const ans = await p.evaluate(() => { const T = window.__KT; return null; });
    const btns = await p.$$('.choice'); if (!btns.length) break;
    for (const bt of btns) { await bt.click(); await p.waitForTimeout(120); if (await bt.evaluate((e) => e.classList.contains('ok'))) break; }
    await p.waitForTimeout(1300);
  }
  const draw = async (mode, perturb) => {
    const box = await (await p.$('#bCv')).boundingBox();
    const P = await p.evaluate(() => window.__KT.refPts(window.__KT.K.find((x) => x.k === '山')));
    for (const s of P) {
      const pts = s.filter((_, i) => i % 2 === 0).concat([s[s.length - 1]]);
      await p.mouse.move(box.x + (pts[0][0] + perturb) / 109 * box.width, box.y + pts[0][1] / 109 * box.height); await p.mouse.down();
      for (const q of pts.slice(1)) await p.mouse.move(box.x + (q[0] + perturb) / 109 * box.width, box.y + q[1] / 109 * box.height, { steps: 2 });
      await p.mouse.up(); await p.waitForTimeout(120);
    }
    return p.$eval('#bMsg', (e) => e.textContent);
  };
  await p.click('.step[data-s="trace"]'); await p.waitForTimeout(300);
  console.log('なぞる:', await draw('trace', 1.5));
  await p.click('.step[data-s="test"]'); await p.waitForTimeout(300);
  console.log('かく:', await draw('test', 4));
  await p.waitForTimeout(3500);
  console.log('かえった:', await p.$eval('#hatch', (e) => e.classList.contains('on')), await p.$eval('#hMsg', (e) => e.textContent));
  await p.screenshot({ path: '/tmp/kt_hatch.png' });
  await p.click('#hOk'); await p.click('#kBack'); await p.waitForTimeout(300);
  console.log('なかま', await p.$eval('#progN', (e) => e.textContent));
  await p.screenshot({ path: '/tmp/kt_home.png' });
  await p.click('.tile[data-k="山"]'); await p.waitForTimeout(1500); await p.screenshot({ path: '/tmp/kt_see.png' });
  await p.click('.step[data-s="quiz"]'); await p.waitForTimeout(300); await p.screenshot({ path: '/tmp/kt_quiz.png' });
  await p.click('.step[data-s="test"]'); await p.waitForTimeout(300); await p.screenshot({ path: '/tmp/kt_test.png' });
  await p.click('#kBack'); await p.click('#bZukan'); await p.waitForTimeout(300); await p.screenshot({ path: '/tmp/kt_zukan.png' });
  console.log('エラー', errs);
  await b.close();
})();
