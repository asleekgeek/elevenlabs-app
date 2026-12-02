// Real playback check: serves the tour over HTTP, starts it, and confirms the audio plays and captions move.
// Run: node play_check.js <port>
const { chromium } = require('playwright');
const path = require('path');
const port = process.argv[2] || '8765';
(async () => {
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const errs = [], failed = [];
  page.on('pageerror', e => errs.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('requestfailed', r => failed.push(r.url() + ' ' + (r.failure() || {}).errorText));
  const media = [];
  page.on('response', r => { if (/\.mp3/.test(r.url())) media.push(r.status() + ' ' + r.url().split('/').pop()); });
  await page.goto(`http://127.0.0.1:${port}/wrapped.html`);
  await page.waitForTimeout(500);
  await page.click('[data-tour-start]');
  const read = () => page.evaluate(() => ({
    title: document.getElementById('tourtitle').textContent, pos: document.getElementById('tourpos').textContent,
    time: document.getElementById('tourtime').textContent, cap: document.getElementById('tourcap').textContent.slice(0, 70),
    btn: document.getElementById('tourplay').textContent, tab: document.querySelector('.tab[aria-selected="true"]').dataset.tab,
  }));
  await page.waitForTimeout(4000); console.log('t+4s ', JSON.stringify(await read()));
  await page.waitForTimeout(8000); console.log('t+12s', JSON.stringify(await read()));
  await page.screenshot({ path: path.join(__dirname, 'shots', 'play-01.png') });
  // Jump through every chapter and let each play a few seconds.
  for (let c = 1; c < 11; c++) {
    await page.selectOption('#toursel', String(c));
    await page.waitForTimeout(3500);
    console.log('ch' + (c + 1), JSON.stringify(await read()));
    if (c === 5 || c === 9) await page.screenshot({ path: path.join(__dirname, 'shots', `play-${String(c + 1).padStart(2, '0')}.png`) });
  }
  console.log('media', JSON.stringify(media));
  console.log('errors', JSON.stringify(errs), 'failed', JSON.stringify(failed));
  await browser.close();
})();
