import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require(path.join(process.env.TEMP || "/tmp", "pw", "node_modules", "playwright-core"));

const BASE_URL = process.env.MINDTRACE_URL || "https://mindtrace-platform-jet.vercel.app";
const OUT_DIR = path.resolve("docs/assets/screenshots");
fs.mkdirSync(OUT_DIR, { recursive: true });
const EDGE_PATH = "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";

async function main() {
  const browser = await chromium.launch({
    executablePath: EDGE_PATH,
    headless: true,
    args: ["--no-sandbox", "--disable-gpu"],
  });

  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    deviceScaleFactor: 1.5,
  });
  const page = await context.newPage();

  const consoleErrors = [];
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  page.on("pageerror", (err) => consoleErrors.push(err.message));

  const routes = [
    ["01_dashboard.png", "/"],
    ["02_scenarios.png", "/scenarios"],
    ["03_cognitive_studio.png", "/studio"],
    ["04_agent_network.png", "/agents"],
    ["05_memory_explorer.png", "/memory"],
    ["06_decision_lab.png", "/decisions"],
    ["07_what_if.png", "/what-if"],
    ["08_experiment_lab.png", "/experiments"],
    ["09_analytics.png", "/analytics"],
    ["10_domains.png", "/domains"],
    ["11_reports.png", "/reports"],
  ];

  for (const [filename, route] of routes) {
    await page.goto(`${BASE_URL}${route}`, { waitUntil: "networkidle", timeout: 45000 });
    await page.waitForTimeout(1200);
    if (route === "/studio") {
      const btn = page.locator("button:has-text('Explain (XAI)')").first();
      if (await btn.isVisible().catch(() => false)) {
        await btn.click();
        await page.waitForTimeout(2500);
      }
    }
    if (route === "/what-if") {
      const btn = page.locator("button:has-text('Compare')").first();
      if (await btn.isVisible().catch(() => false)) {
        await btn.click();
        await page.waitForTimeout(2500);
      }
    }
    await page.screenshot({ path: path.join(OUT_DIR, filename), fullPage: false });
    console.log(`Captured ${filename}`);
  }

  // Arabic RTL screenshot
  await page.goto(`${BASE_URL}/`, { waitUntil: "networkidle", timeout: 45000 });
  await page.waitForTimeout(800);
  const langBtn = page.locator("header button[title='Toggle Language']").first();
  if (await langBtn.isVisible().catch(() => false)) {
    await langBtn.click();
    await page.waitForTimeout(1000);
  }
  await page.screenshot({ path: path.join(OUT_DIR, "12_arabic_rtl.png"), fullPage: false });
  console.log("Captured 12_arabic_rtl.png");

  // Mobile responsive screenshot (390x844)
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE_URL}/`, { waitUntil: "networkidle", timeout: 45000 });
  await page.waitForTimeout(800);
  await page.screenshot({ path: path.join(OUT_DIR, "13_mobile_responsive.png"), fullPage: false });
  console.log("Captured 13_mobile_responsive.png");

  console.log("Console/Page errors:", consoleErrors.length);
  if (consoleErrors.length) console.log(consoleErrors);

  await browser.close();
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
