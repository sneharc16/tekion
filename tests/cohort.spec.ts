import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { signIn } from "./helpers";

test("cohort context never fills cold-start health and remains staff-only", async ({
  page,
}) => {
  await signIn(page, "manager");
  await page.goto("/vehicles/2");
  const card = page.getByRole("region", { name: "Modeled pack context" });
  await expect(card).toBeVisible();
  await expect(card.getByText(/Context only, not an estimate/)).toBeVisible();
  const vehicle = await (await page.request.get("/api/vehicles/2")).json();
  expect(vehicle.assessment.interval).toBeNull();
  expect(vehicle.cohort.status).toBe("context");
  await card.getByText("Assumptions and fleet context").click();
  await expect(
    card.getByText("Published fleet aggregate, not this vehicle"),
  ).toBeVisible();
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 960 });
    await card.scrollIntoViewIfNeeded();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
    await page.screenshot({
      path: `docs/ml/cohort-${width}.png`,
      fullPage: true,
    });
  }
  expect(
    (
      await new AxeBuilder({ page })
        .include(".cohort-context")
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze()
    ).violations,
  ).toEqual([]);
  await page.request.post("/api/session", { data: { role: "sales" } });
  await page.reload();
  await expect(card).toHaveCount(0);
  expect(
    (await (await page.request.get("/api/vehicles/2")).json()).cohort,
  ).toBeUndefined();
});
