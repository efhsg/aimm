import assert from "node:assert/strict";
import { expect } from "@playwright/test";
import { metBrowser } from "./browser.mjs";

await metBrowser(async page => {
  const slot = page.getByLabel("API-sleutel", { exact: true });
  const sluit = page.getByRole("button", { name: "Vergrendelen", exact: true });
  await expect(slot).toBeVisible();
  await slot.fill("onjuist");
  await page.getByRole("button", { name: "Ontgrendelen", exact: true }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText("Onjuiste sleutel");
  await expect(slot).toHaveValue("");

  await slot.fill(process.env.AIMM_API_KEY);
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
}, { ontgrendel: false });
