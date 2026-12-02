const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, '..', 'wrapped.html') + '#landscape');
  await p.waitForTimeout(500);
  await p.evaluate(() => { TAB = 'landscape'; render(false); });
  const el = await p.$('#field');
  await el.screenshot({ path: path.join(__dirname, 'field.png') });
  const txt = await p.evaluate(() => document.querySelector('#field h4').textContent + ' | ' + [...document.querySelectorAll('#field .row .pill')].map(x => x.textContent).join(', '));
  console.log(txt);
  await b.close();
})();
