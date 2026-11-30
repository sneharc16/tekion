import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { signIn } from "./helpers";

test("VoltVault landing, role dashboards and acquisition baseline remain connected", async ({
  page,
}) => {
  await page.goto("/");
  await expect(
    page.getByText("VoltVault · Tek-Qubit concept", { exact: true }),
  ).toBeVisible();
  await expect(
    page.getByText("VoltVault by Tekion", { exact: true }),
  ).toHaveCount(0);
  await page.screenshot({ path: "docs/voltvault-landing-desktop.png" });
  const intelligence = page.locator("#intelligence");
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 960 });
    await intelligence.scrollIntoViewIfNeeded();
    await expect(
      intelligence.getByRole("heading", {
        name: "AI proposes. Evidence decides. A person confirms.",
      }),
    ).toBeVisible();
    await expect(intelligence.getByRole("article")).toHaveCount(3);
    await expect(
      intelligence.getByText(
        "Staff context only. Never used for pricing or buyer reports.",
      ),
    ).toBeVisible();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
    const accessibility = await new AxeBuilder({ page })
      .include("#intelligence")
      .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
      .analyze();
    expect(accessibility.violations).toEqual([]);
    await intelligence.screenshot({
      path: `docs/ml/intelligence-${width}.png`,
    });
  }
  await signIn(page, "technician");
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 960 });
    await expect(
      page.getByRole("heading", { name: "Service Lane", exact: true }),
    ).toBeVisible();
    await expect(page.locator(".recharts-pie-sector").first()).toBeVisible();
    await expect
      .poll(() =>
        page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      )
      .toBeTruthy();
    await page.screenshot({
      path: `docs/voltvault-technician-${width}.png`,
      fullPage: true,
    });
  }
  await page.goto("/vehicles/10");
  await page
    .getByRole("button", { name: "Add intake baseline" })
    .first()
    .click();
  await expect(
    page.getByRole("heading", { name: "Record an intake baseline" }),
  ).toBeVisible();
  const vehicle = await (await page.request.get("/api/vehicles/10")).json();
  await page.getByLabel("Measurement type").selectOption("health");
  await page.getByLabel("Reading (%)").fill("91");
  await page
    .getByLabel("Odometer", { exact: true })
    .fill(String(vehicle.miles));
  await page
    .getByRole("button", { name: "Confirm baseline", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Baseline added to the Timeline" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Open updated appraisal" }).click();
  await page.reload();
  await expect(page.getByText("Baseline only", { exact: true })).toBeVisible();
  const updated = await (await page.request.get("/api/vehicles/10")).json();
  expect(updated.evidence_state).toBe("baseline_only");
  expect(updated.assessment.count).toBe(1);
  expect(updated.life.status).toBe("insufficient_evidence");
  expect(updated.baseline.value).toBe(91);
});
