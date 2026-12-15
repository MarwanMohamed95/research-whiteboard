import { existsSync } from "node:fs";

import { defineConfig, devices } from "@playwright/test";

// The smoke test loads the built static export (`npm run build` writes it to out/), served on
// the loopback interface only.
const PORT = 4173;
const BASE_URL = `http://127.0.0.1:${PORT}`;

if (!existsSync("out/index.html")) {
  throw new Error("No static export found in out/. Run `npm run build` before `npm run e2e`.");
}

export default defineConfig({
  testDir: "./e2e",
  forbidOnly: !!process.env.CI,
  retries: 0,
  reporter: "list",
  use: {
    baseURL: BASE_URL,
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: {
    command: `python3 -m http.server ${PORT} --bind 127.0.0.1 --directory out`,
    url: BASE_URL,
    reuseExistingServer: false,
  },
});
