const { defineConfig, devices } = require('@playwright/test');

module.exports = defineConfig({
  testDir: 'tests/team/e2e',
  timeout: 30000,
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [['list'], ['html', { outputFolder: 'evidence/reports/playwright-report', open: 'never' }]],
  use: {
    baseURL: 'http://127.0.0.1:8000',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [{
    name: 'chromium',
    use: {
      ...devices['Desktop Chrome'],
      channel: process.env.PW_CHANNEL,
      proxy: process.env.PW_PROXY ? { server: process.env.PW_PROXY } : undefined,
      launchOptions: { args: ['--proxy-bypass-list=<-loopback>'] },
    },
  }],
  // Starts the app from a clean seeded database. Stop any server on port 8000 first.
  webServer: {
    command: 'python scripts/e2e_server.py',
    url: 'http://127.0.0.1:8000/accounts/login/',
    // The dedicated PowerShell evidence runner owns and cleans up its server.
    // Normal Playwright runs still start their own clean server.
    reuseExistingServer: process.env.PW_REUSE_SERVER === '1',
    timeout: 120000,
  },
});
