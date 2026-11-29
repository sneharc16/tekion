import { readFileSync } from "node:fs";
import { test, expect } from "@playwright/test";
import { signIn } from "./helpers";

test("reused image requires a manager's explicit recorded review", async ({
  page,
}) => {
  await signIn(page, "technician");
  const upload = await page.request.post("/api/uploads", {
    multipart: {
      file: {
        name: "sample-health.png",
        mimeType: "image/png",
        buffer: readFileSync("data/seed/sample-health.png"),
      },
    },
  });
  const attached = await upload.json();
  const d = await page.request.post("/api/service-visits/1/capture-drafts", {
    data: {
      value: 92,
      measurement: "health",
      date: "2026-11-16",
      odometer: 28500,
      unit: "mi",
      source: "OEM diagnostic tool",
      pack: "original",
      attachment: attached.id,
    },
  });
  expect(d.ok()).toBeTruthy();
  await page.goto("/service/vision-27/capture");
  await page.getByRole("button", { name: "Upload photo", exact: true }).click();
  await page
    .getByLabel("Upload diagnostic image")
    .setInputFiles("data/seed/sample-health.png");
  await expect(
    page.getByText(/This image closely matches evidence attached to EV-2401/),
  ).toBeVisible();
  await expect(
    page.getByText(
      "A manager must review the matching image before confirmation.",
    ),
  ).toBeVisible();
  await expect(page.getByLabel("Image review reason")).toHaveCount(0);
  await page.getByLabel("Measurement type").selectOption("health");
  await page.getByLabel("Reading (%)").fill("92");
  await page.getByLabel("Odometer", { exact: true }).fill("28500");
  await page
    .getByRole("button", { name: "Confirm and add to Timeline", exact: true })
    .click();
  await expect(
    page.getByText(/A manager must review it and record a reason/),
  ).toBeVisible();
  const before = await (
    await page.request.get("/api/vehicles/vision-27")
  ).json();
  expect(before.readings).toHaveLength(0);
  await page.request.post("/api/session", { data: { role: "manager" } });
  await page.reload();
  await page
    .getByLabel("Image review reason")
    .fill(
      "Reviewed both synthetic images and verified the source for this demonstration.",
    );
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({
    path: "docs/ml/integrity-mobile.png",
    fullPage: true,
  });
  await page
    .getByRole("button", { name: "Confirm and add to Timeline", exact: true })
    .click();
  await expect(
    page.getByRole("button", { name: "Open updated appraisal" }),
  ).toBeVisible();
  const after = await (
    await page.request.get("/api/vehicles/vision-27")
  ).json();
  expect(after.readings).toHaveLength(1);
  expect(after.readings[0].integrity.manager_override.reason).toContain(
    "Reviewed both synthetic",
  );
  await page.getByRole("button", { name: "Open updated appraisal" }).click();
  await expect(page.getByText("Manager review recorded")).toBeVisible();
});
