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
  } catch (fout) {
    // Playwright zet ingevulde waarden en verzonden koppen in zijn melding; die komt in het logboek van de proef.
    const cookies = await Promise.all(browser.contexts().map(context => context.cookies())).catch(() => []);
    const geheimen = [key, ...cookies.flat().map(cookie => cookie.value)].filter(waarde => waarde?.length >= 8);
    const tekst = geheimen.reduce((rest, waarde) => rest.replaceAll(waarde, "[verborgen]"), String(fout?.stack ?? fout));
    const schoon = new Error(tekst.split("\n")[0]);
    schoon.stack = tekst;
    throw schoon;
  } finally {
    await browser.close();
  }
}
