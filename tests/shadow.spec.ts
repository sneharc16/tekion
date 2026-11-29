import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { signIn } from "./helpers";

test("shadow comparison is staff-only context with an actual saved backtest", async ({
  page,
}) => {
  await signIn(page, "manager");
  await page.goto("/vehicles/1");
  const card = page.getByRole("region", { name: "Shadow battery model" });
  await expect(
    card.getByRole("heading", {
      name: "Shadow model · not used for pricing or reports",
    }),
  ).toBeVisible();
  await expect(
    card.getByText("Decision interval", { exact: true }),
  ).toBeVisible();
  await card
    .getByText("View synthetic backtest summary and assumptions")
    .click();
  await expect(
    card.getByText(/Synthetic backtest. Validates internal consistency/),
  ).toBeVisible();
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 960 });
    await card.scrollIntoViewIfNeeded();
    await expect
      .poll(() =>
        page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      )
      .toBeTruthy();
    await page.screenshot({
      path: `docs/ml/shadow-${width}.png`,
      fullPage: true,
    });
  }
  const scan = await new AxeBuilder({ page })
    .include(".shadow-model")
    .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
    .analyze();
  expect(scan.violations).toEqual([]);
  await page.request.post("/api/session", { data: { role: "sales" } });
  await page.reload();
  await expect(card).toHaveCount(0);
  const summary = await (await page.request.get("/api/vehicles/1")).json();
  expect(summary.shadow).toBeUndefined();
});
