import { defineConfig } from '@playwright/test';

// Exemple : une baseURL par environnement, lue dans BASE_URL, et une trace au premier nouvel essai
export default defineConfig({
  testDir: './tests',
  retries: 0,
  reporter: 'list',
  use: {
    baseURL: process.env.BASE_URL ?? 'http://localhost:3000',
    trace: 'on-first-retry',
  },
});
