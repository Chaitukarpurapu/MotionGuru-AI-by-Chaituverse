import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';

const require = createRequire(import.meta.url);

// Resolve Playwright from apps/web/node_modules without extra installs
const pwPath = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')), '..', 'apps', 'web', 'node_modules', 'playwright');
const { chromium } = require(pwPath);

const [, , htmlFile, outDir, widthStr, heightStr, fpsStr, framesStr] = process.argv;
const width = Number(widthStr) || 720;
const height = Number(heightStr) || 1280;
const fps = Number(fpsStr) || 24;
const totalFrames = Number(framesStr) || 48;

const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const launchOpts = fs.existsSync(chromeExe)
  ? { executablePath: chromeExe, headless: true, args: ['--no-sandbox', '--disable-gpu-sandbox'] }
  : { headless: true };

const browser = await chromium.launch(launchOpts);
try {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  const fileUrl = 'file:///' + path.resolve(htmlFile).replace(/\\/g, '/');
  await page.goto(fileUrl, { waitUntil: 'load' });
  fs.mkdirSync(outDir, { recursive: true });

  for (let i = 0; i < totalFrames; i++) {
    const sec = i / fps;
    await page.evaluate((t) => {
      if (typeof window.__seekTo === 'function') window.__seekTo(t);
    }, sec);
    const framePath = path.join(outDir, `frame_${String(i).padStart(5, '0')}.png`);
    await page.screenshot({ path: framePath, omitBackground: true });
  }
} finally {
  await browser.close();
}
