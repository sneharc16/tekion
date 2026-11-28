import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { signIn } from "./helpers";

test("VoltLens fields remain proposals with accessible responsive image locations", async ({
  page,
}) => {
  test.setTimeout(120_000);
  await signIn(page, "technician");
  await page.goto("/service/1/capture");
  const before = await (await page.request.get("/api/vehicles/1")).json();
  await page.getByRole("button", { name: "Upload photo", exact: true }).click();
  const uploadResponse = page.waitForResponse(
    (r) => r.url().endsWith("/api/uploads") && r.request().method() === "POST",
  );
  await page
    .getByLabel("Upload diagnostic image")
    .setInputFiles("data/seed/sample-health.png");
  const upload = await (await uploadResponse).json();
  test.skip(
    upload.extraction !== "available",
    "No local OCR provider configured. Install vision requirements and prepare_ocr.py.",
  );
  await page
    .getByRole("button", { name: "Extract with configured OCR", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Proposed from the photo" }),
  ).toBeVisible();
  const health = page
    .locator(".vision-field-list li")
    .filter({ hasText: "Health: 92" });
  await page.getByLabel("Reading (%)").fill("90");
  await health
    .getByRole("button", { name: "Use this value", exact: true })
    .click();
  await expect(page.getByLabel("Reading (%)")).toHaveValue("92");
  const after = await (await page.request.get("/api/vehicles/1")).json();
  expect(after.assessment).toEqual(before.assessment);
  const run = await (
    await page.request.get(`/api/attachments/${upload.id}/analysis`)
  ).json();
  if (run.fields.some((f: any) => f.bbox)) {
    await expect(
      page.getByRole("button", { name: /Health: 92.*Focus detected field/ }),
    ).toBeVisible();
    await page
      .getByRole("button", { name: /Health: 92.*Focus detected field/ })
      .focus();
    await page.keyboard.press("Enter");
    await expect(health).toBeFocused();
  }
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 960 });
    await expect
      .poll(() =>
        page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      )
      .toBeTruthy();
    await page.screenshot({
      path: `docs/ml/vision-capture-${width}.png`,
      fullPage: true,
    });
  }
  const scan = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
    .analyze();
  expect(scan.violations).toEqual([]);
});
