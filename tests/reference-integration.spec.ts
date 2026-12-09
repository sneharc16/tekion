import { expect, test } from "@playwright/test";
import { signIn } from "./helpers";

test("the reference planner and DMS settings use the integrated inventory", async ({
  page,
}) => {
  await signIn(page);
  await page.goto("/circularity");
  await expect(
    page.getByRole("heading", { name: "Measure next" }),
  ).toBeVisible();
  const fleet = await (await page.request.get("/api/vehicles")).json();
  await expect(
    page.getByText(new RegExp(`of ${fleet.total} packs, confident`)),
  ).toBeVisible();
  await page.goto("/settings/sources");
  await expect(page.getByText("Connected by DMS export")).toBeVisible();
  await expect(
    page.getByRole("link", { name: "closed deals", exact: true }),
  ).toBeVisible();
});
