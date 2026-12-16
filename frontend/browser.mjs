import { chromium, expect } from "@playwright/test";

export async function metBrowser(proef, { ontgrendel = true } = {}) {
  const { E2E_BASE_URL: base, E2E_WEB_TARGET: target, AIMM_API_KEY: key } = process.env;
  const host = new URL(base).host;
  const browser = await chromium.launch({ args: [`--host-resolver-rules=MAP ${host} ${target}`] });
  try {
    const page = await browser.newPage();
    await page.goto(base);
    if (ontgrendel) {
      await page.getByLabel("API-sleutel", { exact: true }).fill(key);
      await page.getByRole("button", { name: "Ontgrendelen", exact: true }).click();
      await expect(page.getByRole("button", { name: "Vergrendelen", exact: true })).toBeVisible();
    }
    await proef(page);
  } finally {
    await browser.close();
  }
}
