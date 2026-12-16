import { defineConfig } from '@playwright/test';
import fs from 'fs';

const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const useSystemChrome = fs.existsSync(chromeExe);

export default defineConfig({
  testDir: './tests',
  timeout: 45000,
  use: {
    baseURL: 'http://127.0.0.1:3000',
    headless: true,
    ...(useSystemChrome ? { channel: 'chrome' } : {}),
  },
});
