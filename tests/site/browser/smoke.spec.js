import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { expect, test } from "@playwright/test";
import { assertNoAccessibilityViolations } from "./accessibility.js";
import {
  discoverHtmlRoutes,
  generatedFileForRoute,
  selectSmokeRoutes,
} from "../../../scripts/site/routes.js";

async function openRoute(page, route) {
  const response = await page.goto(route);
  const status = response?.status();
  expect(
    status,
    `Expected ${route} to return HTTP 200; received HTTP ${status ?? "no response"}`,
  ).toBe(200);
}

const siteDirectory = resolve(process.cwd(), "_site");
const localOrigin = new URL("http://127.0.0.1:4173").origin;
const htmlRoutes = discoverHtmlRoutes(siteDirectory);
const smokeRoutes = selectSmokeRoutes(siteDirectory);
const moveRoutes = htmlRoutes.filter(
  (route) => route.startsWith("/moves/") && route !== "/moves/",
);
const lensRoutes = htmlRoutes.filter(
  (route) => route.startsWith("/lenses/") && route !== "/lenses/",
);

if (htmlRoutes.length === 0) {
  throw new Error(
    `No generated HTML pages were discovered in ${siteDirectory}.`,
  );
}

test.beforeEach(async ({ page }) => {
  await page.route("**/*", (route) => {
    const requestOrigin = new URL(route.request().url()).origin;
    return requestOrigin === localOrigin ? route.continue() : route.abort();
  });
});

for (const route of smokeRoutes) {
  test(`${route} is present in generated output and loads`, async ({
    page,
  }) => {
    const outputFile = generatedFileForRoute(siteDirectory, route);
    expect(
      existsSync(outputFile),
      `Jekyll did not generate ${route} at ${outputFile}`,
    ).toBe(true);

    await openRoute(page, route);
    await expect(page.locator("main")).toBeVisible();
    await expect(page.locator("main h1").first()).toHaveText(/\S/);
    await expect(page.locator("footer")).toBeVisible();
    await expect(
      page.locator("footer").getByRole("link", { name: "Home", exact: true }),
    ).toHaveAttribute("href", "/");
  });
}

for (const route of htmlRoutes) {
  test(`${route} has no detectable accessibility violations`, async ({
    page,
  }) => {
    await openRoute(page, route);
    await assertNoAccessibilityViolations(page, route, test.info());
  });
}

test("missing generated route returns an actionable HTTP diagnostic", async ({
  page,
}) => {
  await expect(
    openRoute(page, "/__browser-test-missing-route__/"),
  ).rejects.toThrow(
    /Expected \/__browser-test-missing-route__\/ to return HTTP 200; received HTTP 404/,
  );
});

test("axe identifies a missing image alternative with guidance", async ({
  page,
}) => {
  await page.setContent(`<!doctype html>
    <html lang="en">
      <head><title>Accessibility fixture</title></head>
      <body><main><h1>Fixture</h1><img></main></body>
    </html>`);
  await expect(
    assertNoAccessibilityViolations(page, "image fixture"),
  ).rejects.toThrow(
    /Accessibility violations detected on image fixture[\s\S]*Element: img[\s\S]*Rule: image-alt[\s\S]*Next step:/,
  );
});

test("the Moves index links to every generated move collection page", async ({
  page,
}) => {
  expect(moveRoutes).toEqual([
    "/moves/establish/",
    "/moves/integrate/",
    "/moves/reconcile/",
  ]);
  await page.goto("/moves/");

  for (const route of moveRoutes) {
    const link = page.locator(`main a[href="${route}"]`);
    await expect(link, `The Moves index must link to ${route}`).toBeVisible();
    await link.click();
    await expect(page).toHaveURL(`${localOrigin}${route}`);
    await expect(page.locator("main h1")).toHaveText(/\S/);
    await page.goto("/moves/");
  }
});

test("the Lenses index links to every generated lens collection page", async ({
  page,
}) => {
  expect(lensRoutes).toEqual([
    "/lenses/energy/",
    "/lenses/paradigm/",
    "/lenses/sense/",
  ]);
  await page.goto("/lenses/");

  for (const route of lensRoutes) {
    const link = page.locator(`main a[href="${route}"]`);
    await expect(link, `The Lenses index must link to ${route}`).toBeVisible();
    await link.click();
    await expect(page).toHaveURL(`${localOrigin}${route}`);
    await expect(page.locator("main h1")).toHaveText(/\S/);
    await page.goto("/lenses/");
  }
});

test("footer navigation reaches the Moves and Lenses collection indexes", async ({
  page,
}) => {
  await page.goto("/");
  const footer = page.locator("footer");

  for (const [label, route] of [
    ["Moves", "/moves/"],
    ["Lenses", "/lenses/"],
  ]) {
    const link = footer.getByRole("link", { name: label, exact: true });
    await expect(link).toHaveAttribute("href", route);
    await link.click();
    await expect(page).toHaveURL(`${localOrigin}${route}`);
    await expect(page.locator("main h1")).toBeVisible();
    await page.goto("/");
  }
});

test("the Paper page presents both editions and available downloads in order", async ({
  page,
}) => {
  await page.goto("/paper/");
  const downloads = page.locator("main li");
  const published = process.env.PAPER_PLOP_AVAILABLE === "true";
  await expect(downloads).toHaveText([
    "Author edition — Illustrated",
    published
      ? "Academic edition — Draft proceedings format"
      : "Academic edition — Draft proceedings format (available after publication)",
  ]);
  const base = "https://github.com/basil-one/circle/releases/latest/download/";
  await expect(downloads.nth(0).getByRole("link")).toHaveAttribute(
    "href",
    base + "circle3-paper.pdf",
  );
  const companion = downloads.nth(1).getByRole("link");
  if (published) {
    await expect(companion).toHaveAttribute(
      "href",
      base + "circle3-paper-plop.pdf",
    );
  } else {
    await expect(companion).toHaveCount(0);
  }
});

test("site routes are generated as rendered pages", async () => {
  for (const route of htmlRoutes) {
    const outputFile = generatedFileForRoute(siteDirectory, route);
    expect(
      existsSync(outputFile),
      `${route} should be generated at ${outputFile}`,
    ).toBe(true);
    expect(readFileSync(outputFile, "utf8")).toContain("<main");
  }
});
