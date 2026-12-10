import { expect, test } from "@playwright/test";

test("a manager launches a workspace, filters its work and opens the matching visit", async ({
  page,
}, info) => {
  await page.goto("/");
  await page
    .getByRole("group", { name: "Demo workspaces" })
    .getByRole("button", { name: "Used-car manager" })
    .click();
  const list = page.getByRole("region", { name: "Vehicle worklist" });
  await expect(list).toBeVisible();
  await list.getByRole("button", { name: /^Capture reading/ }).click();
  const first = list.getByRole("link").first();
  const stock = (await first.getAttribute("aria-label"))!.split(" for ")[1];
  const target = await first.getAttribute("href");
  const search = list.getByRole("searchbox");
  await search.fill("no-such-stock");
  await expect(
    list.getByText("No vehicles match these filters."),
  ).toBeVisible();
  await list.getByRole("button", { name: "Clear filters" }).click();
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 920 });
    await expect
      .poll(() =>
        page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      )
      .toBe(true);
    await page.screenshot({ path: info.outputPath("desk-" + width + ".png") });
  }
  await search.fill(stock);
  await expect(list.getByRole("link")).toHaveCount(1);
  await list.getByRole("link").click();
  await expect(page).toHaveURL(new RegExp(target + "$"));
  await expect(page.getByLabel("Reading (%)")).toBeVisible();
});
