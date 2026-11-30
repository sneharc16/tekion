import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { signIn } from "./helpers";

test("staff model ledger uses saved results and sales never sees assist tooling", async ({
  page,
}) => {
  await signIn(page, "manager");
  const tile = page.getByRole("region", { name: "AI assist activity" });
  await expect(tile).toBeVisible();
  await expect(tile.getByText("Saved activity", { exact: true })).toBeVisible();
  await page.goto("/settings/sources");
  const ledger = page.getByRole("region", { name: "Models ledger" });
  await expect(ledger.getByRole("article")).toHaveCount(11);
  const rules = ledger.getByRole("article").filter({
    has: page.getByRole("heading", {
      name: "VoltLens field rules",
      exact: true,
    }),
  });
  await rules.getByText("Sources, evaluation and fallback").click();
  await expect(
    rules.getByText("SOC-trap false health: 0 / 100 synthetic cases"),
  ).toBeVisible();
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 960 });
    await ledger.scrollIntoViewIfNeeded();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
    await page.screenshot({
      path: `docs/ml/models-${width}.png`,
      fullPage: true,
    });
  }
  expect(
    (
      await new AxeBuilder({ page })
        .include(".model-ledger")
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze()
    ).violations,
  ).toEqual([]);
  await page.request.post("/api/session", { data: { role: "sales" } });
  await page.reload();
  await expect(ledger).toHaveCount(0);
  await page.goto("/dashboard");
  await expect(tile).toHaveCount(0);
});
