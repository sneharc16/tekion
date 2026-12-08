import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { signIn } from "./helpers";

test("manager can inspect advisory debate, trial and local feedback", async ({
  page,
}) => {
  await signIn(page, "manager");
  await page.goto("/vehicles/council-29");
  await expect(page.getByRole("button", { name: "Council" })).toBeVisible();
  await page.getByRole("button", { name: "Council" }).click();
  const panel = page.getByRole("region", { name: "VoltVault Council" });
  await expect(
    panel.getByText("Advisory. The decision is yours."),
  ).toBeVisible();
  await expect(
    panel.getByRole("heading", { name: "The debate" }),
  ).toBeVisible();
  await expect(
    panel.getByRole("heading", { name: "Argument map" }),
  ).toBeVisible();
  await panel.getByRole("button", { name: "Decide differently" }).click();
  await expect(
    panel.getByText("Enter a reason of at least 10 characters."),
  ).toBeVisible();
  await panel
    .getByRole("textbox", { name: "Reason if deciding differently" })
    .fill("Need independent test before offer.");
  await panel.getByRole("button", { name: "Decide differently" }).click();
  await expect(panel.getByText(/Saved in this browser only/)).toBeVisible();
  const scan = await new AxeBuilder({ page })
    .include(".council-workspace")
    .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
    .analyze();
  expect(scan.violations).toEqual([]);
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 960 });
    await expect
      .poll(() =>
        page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      )
      .toBeTruthy();
  }
});

test("sales cannot see Council review data", async ({ page }) => {
  await signIn(page, "sales");
  await page.goto("/vehicles/29");
  await expect(page.getByRole("button", { name: "Council" })).toHaveCount(0);
  const sales = await page.request.get("/api/vehicles/2").then((r) => r.json());
  expect(sales.council_review).toBeUndefined();
  expect(sales.council_trials).toBeUndefined();
});
