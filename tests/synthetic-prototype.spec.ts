import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { signIn } from "./helpers";

test("synthetic CPU regions are labelled experimental and never create a health reading", async ({
  page,
}) => {
  test.setTimeout(120000);
  await signIn(page, "technician");
  const ledger = await (await page.request.get("/api/models")).json();
  test.skip(
    !ledger.models.some((m: any) => m.id === "scene" && m.synthetic),
    "Enable VISION_SYNTHETIC_MODELS=true after building the local synthetic artifact.",
  );
  await page.goto("/service/1/capture");
  const before = await (await page.request.get("/api/vehicles/1")).json();
  await page.getByRole("button", { name: "Upload photo", exact: true }).click();
  const uploadResponse = page.waitForResponse(
    (r) => r.url().endsWith("/api/uploads") && r.request().method() === "POST",
  );
  await page
    .getByLabel("Upload diagnostic image")
    .setInputFiles("data/seed/prototype/instrument_cluster.jpg");
  const upload = await (await uploadResponse).json();
  await page
    .getByRole("button", { name: "Extract with configured OCR", exact: true })
    .click();
  const regions = page.getByRole("region", {
    name: "Experimental region detections",
  });
  await expect(regions).toBeVisible();
  await expect(regions.getByText(/Synthetic-trained prototype/)).toBeVisible();
  await expect(page.getByLabel("Reading (%)")).toHaveValue("");
  const run = await (
    await page.request.get(`/api/attachments/${upload.id}/analysis`)
  ).json();
  expect(run.odometer.synthetic).toBe(true);
  expect(run.candidate.value).toBeNull();
  const after = await (await page.request.get("/api/vehicles/1")).json();
  expect(after.assessment).toEqual(before.assessment);
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 960 });
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
    await page
      .locator(".vision-review")
      .screenshot({ path: `docs/ml/prototype-${width}.png` });
  }
  expect(
    (
      await new AxeBuilder({ page })
        .include(".vision-review")
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze()
    ).violations,
  ).toEqual([]);
  await page.request.post("/api/session", { data: { role: "sales" } });
  expect(
    (await page.request.get(`/api/attachments/${upload.id}/analysis`)).status(),
  ).toBe(403);
});
