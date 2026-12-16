// Draai vanuit de tools-service van een geïsoleerde worktree (zie README).
import assert from "node:assert/strict";
import { chromium, expect } from "@playwright/test";

const { E2E_BASE_URL: base, E2E_WEB_TARGET: target, AIMM_API_KEY: key } = process.env;
const host = new URL(base).host;
const browser = await chromium.launch({ args: [`--host-resolver-rules=MAP ${host} ${target}`] });

try {
  const page = await browser.newPage();
  const slot = page.getByLabel("API-sleutel", { exact: true });
  const sluit = page.getByRole("button", { name: "Vergrendelen", exact: true });
  await page.goto(base);
  await expect(slot).toBeVisible();
  await slot.fill("onjuist");
  await page.getByRole("button", { name: "Ontgrendelen", exact: true }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText("Onjuiste sleutel");
  await expect(slot).toHaveValue("");

  await slot.fill(key);
  await page.getByRole("button", { name: "Ontgrendelen", exact: true }).click();
  await expect(sluit).toBeVisible();
  const cookie = (await page.context().cookies()).find(c => c.name === "aimm_session");
  assert(cookie?.httpOnly && cookie.sameSite === "Strict" && cookie.path === "/api/v1");
  await page.reload();
  await expect(sluit).toBeVisible();
  await sluit.click();
  await expect(slot).toBeVisible();
  await page.reload();
  await expect(slot).toBeVisible();
  assert.equal(await page.evaluate(async () => (await fetch("/api/v1/auth/session")).status), 401);
  console.log("Playwright: toegang, onjuiste sleutel, sessie, herladen en vergrendelen in orde.");
} finally {
  await browser.close();
}
