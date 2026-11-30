import { writeFile } from "node:fs/promises";
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { signIn } from "./helpers";

test("scan log proposals fill a recoverable draft and require confirmation", async ({
  page,
}) => {
  await signIn(page, "technician");
  await page.goto("/service/17/capture");
  await page
    .getByRole("button", { name: "Import scan-tool log", exact: true })
    .click();
  await page
    .getByLabel("Scan-tool CSV file")
    .setInputFiles("data/seed/logs/health-session.csv");
  const before = await (await page.request.get("/api/vehicles/17")).json();
  await page
    .getByRole("button", { name: "Review scan-tool log", exact: true })
    .click();
  await expect(
    page.getByText("92.05% reported battery health", { exact: true }),
  ).toBeVisible();
  const after = await (await page.request.get("/api/vehicles/17")).json();
  expect(after.readings.length).toBe(before.readings.length);
  await page
    .getByRole("button", { name: "Use as draft values", exact: true })
    .click();
  await expect(page.getByLabel("Reading (%)")).toHaveValue("92.05");
  await page.reload();
  await expect(
    page.getByRole("button", { name: "Import scan-tool log", exact: true }),
  ).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByLabel("Reading (%)")).toHaveValue("92.05");
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 960 });
    await page.evaluate(() => scrollTo(0, 0));
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
    await page.screenshot({
      path: `docs/ml/scan-log-${width}.png`,
      fullPage: true,
    });
  }
  expect(
    (
      await new AxeBuilder({ page })
        .include(".scan-log")
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze()
    ).violations,
  ).toEqual([]);
  await page
    .getByRole("button", { name: "Confirm and add to Timeline" })
    .click();
  await expect(
    page.getByText("Reading added to the Timeline", { exact: true }),
  ).toBeVisible();
  const saved = await (await page.request.get("/api/vehicles/17")).json();
  expect(saved.readings.length).toBe(before.readings.length + 1);
  expect(
    saved.readings.some(
      (r: any) =>
        r.scan_provenance?.run_id && r.source === "Third-party scan tool log",
    ),
  ).toBeTruthy();
  await page.request.post("/api/session", { data: { role: "manager" } });
  const report = await (
    await page.request.post("/api/vehicles/17/reports", { data: {} })
  ).json();
  await page.request.post(`/api/reports/${report.id}/publish`, { data: {} });
  await page.goto(`/r/${report.token}`);
  await expect(
    page.getByText("Scan-tool log, reviewed by staff", { exact: true }),
  ).toBeVisible();
  const snapshot = await (
    await page.request.get(`/api/public/reports/${report.token}`)
  ).json();
  expect(JSON.stringify(snapshot)).not.toContain("scan_provenance");
  expect(JSON.stringify(snapshot)).not.toContain("accepted_unchanged");
  await writeFile(
    "docs/ml/scan-report-snapshot.json",
    JSON.stringify({ snapshot, url: page.url() }, null, 2),
  );
  const download = page.waitForEvent("download");
  await page.getByRole("link", { name: "Download PDF" }).click();
  await (await download).saveAs("docs/ml/scan-report.pdf");
});
