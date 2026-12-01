// Takes a screenshot of every chapter of the walkthrough page.
//   node walkthrough/screenshots.js            -> outputs/screenshots/NN-chapter.jpg (desktop, light)
//   node walkthrough/screenshots.js check DIR  -> quick review set (desktop, phone, dark) into DIR
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const ROOT = path.resolve(__dirname, '..');
const PAGE = 'file://' + path.join(ROOT, 'walkthrough', 'index.html');
const CHAPTERS = ['glance', 'start', 'atmosphere', 'inlet', 'compressor', 'burner', 'turbine', 'ram', 'nozzle', 'cooling', 'twin', 'mission', 'body', 'boom', 'cost', 'plan', 'trust'];
const SLIDER = { start: 2.2, atmosphere: 18, inlet: 2.6, compressor: 20, burner: 30, turbine: 2.4, ram: 34, nozzle: 24, cooling: 12, mission: 30, body: 2, boom: 20, cost: 2, plan: 2 };

async function shoot(browser, outDir, opts) {
  const ctx = await browser.newContext({ viewport: opts.viewport, deviceScaleFactor: opts.scale, colorScheme: opts.scheme });
  const page = await ctx.newPage();
  const problems = [];
  page.on('console', m => { if (m.type() === 'error') problems.push(m.text()); });
  page.on('pageerror', e => problems.push(String(e)));
  for (const [i, id] of CHAPTERS.entries()) {
    await page.goto(PAGE + '#' + id);
    await page.reload();
    if (opts.depth) await page.click('.depth button[data-depth="' + opts.depth + '"]');
    if (SLIDER[id] !== undefined) {
      await page.$eval('#c-' + id, (el, v) => { el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); }, SLIDER[id]);
    }
    await page.waitForTimeout(id === 'twin' ? 5200 : 1800);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    if (overflow > 1) problems.push(id + ': page scrolls sideways by ' + overflow + 'px');
    const ext = opts.jpeg ? '.jpg' : '.png';
    await page.screenshot(Object.assign({ path: path.join(outDir, opts.prefix + String(i).padStart(2, '0') + '-' + id + ext), fullPage: opts.full }, opts.jpeg ? { type: 'jpeg', quality: 70 } : {}));
  }
  await ctx.close();
  return problems;
}

(async () => {
  const check = process.argv[2] === 'check';
  const outDir = check ? process.argv[3] : path.join(ROOT, 'outputs', 'screenshots');
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  let problems = [];
  if (check) {
    problems = problems.concat(await shoot(browser, outDir, { viewport: { width: 1280, height: 860 }, scale: 1, scheme: 'light', prefix: 'd-', full: true, depth: process.argv[4] }));
    problems = problems.concat(await shoot(browser, outDir, { viewport: { width: 390, height: 800 }, scale: 1, scheme: 'dark', prefix: 'm-', full: true }));
  } else {
    problems = await shoot(browser, outDir, { viewport: { width: 1280, height: 860 }, scale: 2, scheme: 'light', prefix: '', full: true, jpeg: true });
  }
  await browser.close();
  console.log(problems.length ? 'PROBLEMS:\n' + problems.join('\n') : 'no console errors, no sideways scrolling');
  process.exit(problems.length ? 1 : 0);
})();
