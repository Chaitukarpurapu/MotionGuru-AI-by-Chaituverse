import { test, expect } from '@playwright/test';

const ROUTES = [
  '/', '/discover', '/studio', '/motion', '/captions', '/camera',
  '/sound', '/transitions', '/assets', '/3d', '/prompts', '/decode',
  '/github', '/templates', '/brand-kit', '/projects', '/favorites',
  '/collections', '/learn', '/docs', '/settings',
];

test.describe('MotionGuru AI by Chaituverse — 21 Pages & Interactive Flows', () => {
  test('all 21 routes render cleanly on desktop without console/page errors', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.setViewportSize({ width: 1280, height: 800 });
    for (const route of ROUTES) {
      const resp = await page.goto(route, { waitUntil: 'domcontentloaded' });
      expect(resp?.status(), `Route ${route} HTTP status`).toBe(200);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
      expect(overflow, `Desktop horizontal overflow on ${route}`).toBe(false);
    }
    expect(errors).toEqual([]);
  });

  test('mobile layout (390x844) has zero horizontal overflow across key routes', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    for (const route of ['/', '/studio', '/captions', '/decode', '/settings']) {
      await page.goto(route, { waitUntil: 'domcontentloaded' });
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
      expect(overflow, `Mobile horizontal overflow on ${route}`).toBe(false);
    }
  });

  test('home hero layers, click-any-effect, and studio NL editing work interactively', async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto('/', { waitUntil: 'domcontentloaded' });
    await expect(page.getByText('Every frame has a blueprint.')).toBeVisible();

    // Toggle hero frame assembly
    const explodeBtn = page.getByRole('button', { name: /Reassemble Frame|Explode 11 Layers/i });
    await explodeBtn.click();

    // Click an effect in Signature Demo
    await page.getByRole('button', { name: /Animated Workflow Pipeline/i }).click();
    await expect(page.getByText(/Script -> Voice -> 3D FX -> MP4/i)).toBeVisible();

    // Studio NL Editing & Undo/Redo
    await page.goto('/studio', { waitUntil: 'domcontentloaded' });
    const nlInput = page.getByPlaceholder(/Natural language command/i);
    await nlInput.fill('5 seconds daggara globe add cheyi.');
    await page.getByRole('button', { name: /Apply AI Edit/i }).click();
    await expect(page.getByRole('button', { name: /Undo edit/i })).toBeEnabled();

    // Caption Lab live custom preview
    await page.goto('/captions', { waitUntil: 'domcontentloaded' });
    const capInput = page.getByLabel('Custom caption preview text');
    await capInput.fill('MotionGuru తెలుగు & English Test');
    await expect(page.getByText('తెలుగు', { exact: true }).first()).toBeVisible();

    // Decoder, Camera Lab, Brand Kit, and Live Settings Doctor
    await page.goto('/decode', { waitUntil: 'domcontentloaded' });
    await page.getByRole('button', { name: /VIDEO\.md Blueprint/i }).click();
    await expect(page.getByText(/Shot-by-Shot Breakdown/i)).toBeVisible();

    await page.goto('/camera', { waitUntil: 'domcontentloaded' });
    await page.getByRole('button', { name: /Real 3D Camera/i }).click();
    await expect(page.getByText(/Dolly In/i).first()).toBeVisible();

    await page.goto('/brand-kit', { waitUntil: 'domcontentloaded' });
    await expect(page.getByText('SWINGDOM')).toBeVisible();

    await page.goto('/settings', { waitUntil: 'domcontentloaded' });
    await expect(page.getByText(/cpu_cores/i)).toBeVisible();
  });
});
