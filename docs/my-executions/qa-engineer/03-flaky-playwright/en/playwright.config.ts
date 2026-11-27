import { defineConfig } from '@playwright/test';

// Example: one baseURL per environment, read from BASE_URL, and a trace on the first retry
export default defineConfig({
  testDir: './tests',
  retries: 0,
  reporter: 'list',
  use: {
    baseURL: process.env.BASE_URL ?? 'http://localhost:3000',
    trace: 'on-first-retry',
  },
});
