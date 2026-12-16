import { createRequire } from 'module';
import { spawn } from 'child_process';
import http from 'http';
import fs from 'fs';
import path from 'path';

const require = createRequire(import.meta.url);
const scriptDir = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const repoRoot = path.resolve(scriptDir, '..');
const threeDir = path.resolve(repoRoot, 'apps', 'web', 'node_modules', 'three');
const pwPath = path.resolve(repoRoot, 'apps', 'web', 'node_modules', 'playwright');
const { chromium } = require(pwPath);

// Mode A: node stream_canvas_frames.mjs <htmlFile> <outMp4> <width> <height> <fps> <totalFrames> [sourceVideo] [matteVideo]
// Mode B: node stream_canvas_frames.mjs <htmlFile> <stillOutPng> <width> <height> <fps> still <tSec>
const [, , htmlFile, targetOut, widthStr, heightStr, fpsStr, modeOrFrames, extraArg1, extraArg2] = process.argv;
const width = Number(widthStr) || 720;
const height = Number(heightStr) || 1280;
const fps = Number(fpsStr) || 24;
const isStill = modeOrFrames === 'still';
const totalFrames = isStill ? 1 : (Number(modeOrFrames) || 48);

function startStaticServer(htmlPath) {
  const htmlAbs = path.resolve(htmlPath);
  const server = http.createServer((req, res) => {
    const reqUrl = (req.url || '/').split('?')[0];
    if (reqUrl === '/' || reqUrl === '/scene.html') {
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      fs.createReadStream(htmlAbs).pipe(res);
      return;
    }
    if (reqUrl === '/favicon.ico') {
      res.writeHead(204);
      res.end();
      return;
    }
    if (reqUrl.startsWith('/three/') && fs.existsSync(threeDir)) {
      const rel = reqUrl.slice('/three/'.length);
      const full = path.resolve(threeDir, rel);
      if (full.startsWith(threeDir) && fs.existsSync(full) && fs.statSync(full).isFile()) {
        const ext = path.extname(full);
        const mime = ext === '.js' || ext === '.mjs' ? 'text/javascript; charset=utf-8' : 'application/octet-stream';
        res.writeHead(200, { 'Content-Type': mime });
        fs.createReadStream(full).pipe(res);
        return;
      }
    }
    res.writeHead(404);
    res.end('Not Found');
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port })));
}

const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const launchOpts = fs.existsSync(chromeExe)
  ? {
      executablePath: chromeExe,
      headless: true,
      args: ['--no-sandbox', '--disable-gpu-sandbox', '--use-gl=angle', '--use-angle=swiftshader-webgl', '--enable-webgl'],
    }
  : { headless: true, args: ['--use-gl=angle', '--use-angle=swiftshader-webgl', '--enable-webgl'] };

const { server, port } = await startStaticServer(htmlFile);
const browser = await chromium.launch(launchOpts);

try {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  await page.goto(`http://127.0.0.1:${port}/scene.html`, { waitUntil: 'load' });
  await page.waitForFunction(() => window.__READY === true || typeof window.__seekTo === 'function', { timeout: 10000 });
  // Give async module script a tick if __READY flag is defined asynchronously
  await page.evaluate(async () => {
    if (window.__READY_PROMISE) await window.__READY_PROMISE;
  });

  if (isStill) {
    const tSec = Number(extraArg1) || 0;
    await page.evaluate((t) => {
      if (typeof window.__setPlaneMode === 'function') window.__setPlaneMode('all');
      if (typeof window.__seekTo === 'function') window.__seekTo(t);
    }, tSec);
    fs.mkdirSync(path.dirname(path.resolve(targetOut)), { recursive: true });
    await page.screenshot({ path: targetOut, omitBackground: true });
  } else {
    fs.mkdirSync(path.dirname(path.resolve(targetOut)), { recursive: true });
    const sourceVideo = extraArg1 && fs.existsSync(extraArg1) ? path.resolve(extraArg1) : null;
    const matteVideo = extraArg2 && fs.existsSync(extraArg2) ? path.resolve(extraArg2) : null;
    const durationSec = (totalFrames / fps).toFixed(3);
    let behindMovPath = null;

    // Pass 1 (optional): stream Behind-Presenter layer into a zero-reencode RGBA PNG mov when matteVideo is active
    if (sourceVideo && matteVideo) {
      behindMovPath = path.join(path.dirname(path.resolve(targetOut)), 'behind_plane.mov');
      await page.evaluate(() => {
        if (typeof window.__setPlaneMode === 'function') window.__setPlaneMode('none');
      });
      const blankPng = await page.screenshot({ omitBackground: true, type: 'png' });

      const behindFf = spawn(
        'ffmpeg',
        ['-hide_banner', '-loglevel', 'error', '-nostdin', '-y', '-f', 'image2pipe', '-c:v', 'png', '-r', String(fps), '-i', '-', '-c:v', 'copy', behindMovPath],
        { stdio: ['pipe', 'inherit', 'inherit'] }
      );
      const behindDone = new Promise((resolve, reject) => {
        behindFf.on('error', reject);
        behindFf.on('exit', (code) => (code === 0 ? resolve() : reject(new Error(`behind ffmpeg exited ${code}`))));
      });

      for (let i = 0; i < totalFrames; i++) {
        const sec = i / fps;
        const active = await page.evaluate((t) => (typeof window.__hasBehindAt === 'function' ? window.__hasBehindAt(t) : false), sec);
        let buf = blankPng;
        if (active) {
          await page.evaluate((t) => {
            window.__setPlaneMode('behind');
            window.__seekTo(t);
          }, sec);
          buf = await page.screenshot({ omitBackground: true, type: 'png' });
        }
        if (!behindFf.stdin.write(buf)) {
          await new Promise((r) => behindFf.stdin.once('drain', r));
        }
      }
      behindFf.stdin.end();
      await behindDone;
      await page.evaluate(() => {
        if (typeof window.__setPlaneMode === 'function') window.__setPlaneMode('fg');
      });
    } else {
      await page.evaluate(() => {
        if (typeof window.__setPlaneMode === 'function') window.__setPlaneMode('all');
      });
    }

    // Pass 2: stream Foreground PNG frames directly to final compositing FFmpeg pipe
    let ffArgs;
    if (sourceVideo && matteVideo && behindMovPath) {
      ffArgs = [
        '-hide_banner', '-loglevel', 'error', '-nostdin', '-y',
        '-i', sourceVideo,
        '-i', matteVideo,
        '-i', behindMovPath,
        '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
        '-filter_complex',
        `[0:v]fps=${fps},scale=${width}:${height}:force_original_aspect_ratio=increase,crop=${width}:${height},split=2[base][fg_raw];` +
        `[fg_raw][1:v]alphamerge[person_fg];` +
        `[2:v]format=rgba[behind_rgba];` +
        `[3:v]format=rgba[fg_rgba];` +
        `[base][behind_rgba]overlay=0:0:shortest=1[with_behind];` +
        `[with_behind][person_fg]overlay=0:0:shortest=1[with_person];` +
        `[with_person][fg_rgba]overlay=0:0:shortest=1[vout]`,
        '-map', '[vout]', '-map', '0:a?',
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-t', durationSec, '-movflags', '+faststart', targetOut,
      ];
    } else if (sourceVideo) {
      ffArgs = [
        '-hide_banner', '-loglevel', 'error', '-nostdin', '-y',
        '-i', sourceVideo,
        '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
        '-filter_complex',
        `[0:v]fps=${fps},scale=${width}:${height}:force_original_aspect_ratio=increase,crop=${width}:${height}[bg];[1:v]format=rgba[ov_rgba];[bg][ov_rgba]overlay=0:0:shortest=1[vout]`,
        '-map', '[vout]', '-map', '0:a?',
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-t', durationSec, '-movflags', '+faststart', targetOut,
      ];
    } else {
      ffArgs = [
        '-hide_banner', '-loglevel', 'error', '-nostdin', '-y',
        '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-an', '-movflags', '+faststart', targetOut,
      ];
    }

    const ff = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'inherit', 'inherit'] });
    const ffDone = new Promise((resolve, reject) => {
      ff.on('error', reject);
      ff.on('exit', (code) => (code === 0 ? resolve() : reject(new Error(`ffmpeg exited ${code}`))));
    });

    for (let i = 0; i < totalFrames; i++) {
      const sec = i / fps;
      await page.evaluate((t) => {
        if (typeof window.__seekTo === 'function') window.__seekTo(t);
      }, sec);
      const pngBuf = await page.screenshot({ omitBackground: true, type: 'png' });
      if (!ff.stdin.write(pngBuf)) {
        await new Promise((r) => ff.stdin.once('drain', r));
      }
    }
    ff.stdin.end();
    await ffDone;
  }
} finally {
  await browser.close();
  server.close();
}
