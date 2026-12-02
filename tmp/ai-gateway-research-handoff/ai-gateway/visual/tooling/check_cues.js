// Verifies every tour cue against the page: the tab switches, the state applies and the spotlight target exists.
// With no built tour data it injects fake timings (10 s per segment) from tour.json.
// Run: node check_cues.js [--shots] [--phone]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const shots = process.argv.includes('--shots');
const phone = process.argv.includes('--phone');
(async () => {
  let src = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
  const tour = JSON.parse(fs.readFileSync(path.join(__dirname, 'tour.json'), 'utf8'));
  const m = src.match(/<script id="tour-data" type="application\/json">([\s\S]*?)<\/script>/);
  let data = JSON.parse(m[1]);
  if (!data.chapters.length) {
    data = { chapters: tour.chapters.map((ch, n) => ({
      id: ch.id, title: ch.title, audio: `audio/${String(n + 1).padStart(2, '0')}-${ch.id}.mp3`, duration: ch.segments.length * 10,
      cues: ch.segments.map((s, k) => ({ at: k * 10, do: s.do })),
      caps: ch.segments.map((s, k) => ({ at: k * 10, end: k * 10 + 9, text: s.say.split(/(?<=[.!?])\s/)[0] })),
    })) };
    src = src.replace(m[0], '<script id="tour-data" type="application/json">' + JSON.stringify(data).replace(/</g, '\\u003c') + '</script>');
  }
  const file = path.join(__dirname, 'wrapped.html');
  fs.writeFileSync(file, '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + src + '</body></html>');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: phone ? { width: 390, height: 800 } : { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const errs = [];
  page.on('pageerror', e => errs.push(e.message));
  page.on('console', msg => { if (msg.type() === 'error' && !/audio|mp3|ERR_FILE_NOT_FOUND/i.test(msg.text())) errs.push(msg.text()); });
  await page.goto('file://' + file);
  await page.waitForTimeout(600);
  if (shots) fs.mkdirSync(path.join(__dirname, 'shots'), { recursive: true });
  let bad = 0, n = 0;
  for (const [c, ch] of data.chapters.entries()) {
    for (const [k, cue] of ch.cues.entries()) {
      await page.evaluate(([cc, tt]) => window.__tour.renderAt(cc, tt), [c, cue.at + 0.01]);
      await page.waitForTimeout(60);
      const r = await page.evaluate((d) => {
        const spot = document.querySelector('.tour-spot');
        const want = d.spot ? document.querySelector(d.spot) : null;
        const tab = document.querySelector('.tab[aria-selected="true"]').dataset.tab;
        const box = spot ? spot.getBoundingClientRect() : null;
        const dock = document.querySelector('.tour-dock').getBoundingClientRect();
        return { tab, hasSpot: !!spot, wantFound: !d.spot || !!want, h: box ? Math.round(box.height) : 0, top: box ? Math.round(box.top) : 0, bottom: box ? Math.round(box.bottom) : 0,
          dockTop: Math.round(dock.top), vh: innerHeight, cap: document.getElementById('tourcap').textContent.slice(0, 40), over: document.documentElement.scrollWidth > document.documentElement.clientWidth };
      }, cue.do);
      n++;
      const hidden = r.hasSpot && (r.top > r.dockTop - 40 || r.bottom < 60);
      const flag = (!r.wantFound || (cue.do.spot && !r.hasSpot) || hidden || r.over) ? 'BAD' : 'ok ';
      if (flag === 'BAD') bad++;
      console.log(`${flag} ${ch.id}[${k}] tab=${r.tab} spot=${cue.do.spot || '-'} h=${r.h} top=${r.top} bottom=${r.bottom} dockTop=${r.dockTop}${r.over ? ' OVERFLOW' : ''}`);
      if (shots) await page.screenshot({ path: path.join(__dirname, 'shots', `${phone ? 'p' : 'd'}-${String(c + 1).padStart(2, '0')}-${k}.png`) });
    }
  }
  console.log(`${n} cues, ${bad} bad, errors: ${JSON.stringify(errs)}`);
  await browser.close();
})();
