import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import test from 'node:test';
import { responsiveViewports } from '../../scripts/site/routes.js';
import { summarizeRendering } from '../../scripts/site/summarize_rendering.mjs';

const routes = ['/', '/moves/'];
const sourceSha = 'a'.repeat(40);
const smoke = (route) => `${route} is present in generated output and loads`;
const axe = (route) => `${route} has no detectable accessibility violations`;
const responsive = (route, width) => `Responsive usability: ${route} at ${width}px`;
const spec = (title, status = 'passed', scanned = false, diagnostic) => ({
  title,
  tests: [{
    annotations: scanned ? [{ type: 'axe-scan-complete' }] : [],
    results: status === 'no result' ? [] : [{ status, error: diagnostic && { message: diagnostic } }]
  }]
});

function expectedSpecs(routes) {
  return routes.flatMap((route) => [
    spec(smoke(route)),
    spec(axe(route), 'passed', true),
    ...responsiveViewports.map((width) => spec(responsive(route, width)))
  ]);
}

const report = (specs) => JSON.stringify({ suites: [{ suites: [{ specs }] }] });
const summarize = (specs, overrides = {}) => summarizeRendering({
  reportContents: report(specs), expectedRoutes: routes,
  sourceSha, buildOutcome: 'success', smokeOutcome: 'success', ...overrides
});

test('reports the complete generated-route, axe and viewport evidence', () => {
  const result = summarize(expectedSpecs(routes));
  assert.equal(result.failed, false);
  assert.match(result.markdown, new RegExp(sourceSha));
  assert.match(result.markdown, /Smoke routes .*2\/2 passed/);
  assert.match(result.markdown, /2\/2 scans completed/);
  assert.match(result.markdown, /320, 768, 1280 px.*6\/6 passed/);
});

test('missing, duplicate, unexpected and unscanned cases fail closed', () => {
  const specs = expectedSpecs(routes).filter(({ title }) => title !== responsive('/moves/', 768));
  specs.push(spec(smoke('/')), spec(responsive('/other/', 320)));
  specs.find((item) => item.title === axe('/')).tests[0].annotations = [];
  const result = summarize(specs);
  assert.equal(result.failed, true);
  assert.match(result.markdown, /Duplicate case/);
  assert.match(result.markdown, /Missing case: Responsive usability: \/moves\/ at 768px/);
  assert.match(result.markdown, /Unexpected case.*other/);
  assert.match(result.markdown, /Missing completed axe scan/);
});

test('reports failures and real diagnostics alongside skipped and unfinished cases', () => {
  const specs = expectedSpecs(routes);
  specs[0] = spec(smoke('/'), 'failed', false, 'Expected HTTP 200; received HTTP 404');
  specs[2] = spec(responsive('/', 320), 'skipped');
  specs[3] = spec(responsive('/', 768), 'no result');
  const result = summarize(specs, { buildOutcome: 'failure', smokeOutcome: 'cancelled' });
  assert.equal(result.failed, true);
  assert.match(result.markdown, /Browser suite \*\*cancelled\*\*/);
  assert.match(result.markdown, /Expected HTTP 200; received HTTP 404/);
  assert.match(result.markdown, /1 skipped, 1 incomplete/);
});

test('unavailable, empty and malformed reports cannot pass a green browser step', () => {
  for (const reportContents of [undefined, '{', JSON.stringify({ suites: [] })]) {
    assert.equal(summarize([], { reportContents }).failed, true);
  }
  const malformed = summarize([], { reportContents: JSON.stringify({ suites: [{ specs: 'bad' }] }) });
  assert.match(malformed.markdown, /report malformed/);
  const noRoutes = summarize(expectedSpecs(routes), { expectedRoutes: undefined });
  assert.equal(noRoutes.failed, true);
  assert.match(noRoutes.markdown, /Expected routes are unavailable/);
});

test('the CLI writes evidence and rejects missing coverage even after Playwright success', () => {
  const directory = mkdtempSync(join(tmpdir(), 'circle-rendering-test-'));
  try {
    const site = join(directory, '_site');
    mkdirSync(site);
    writeFileSync(join(site, 'index.html'), '');
    const resultsFile = join(directory, 'playwright.json');
    const summaryFile = join(directory, 'summary.md');
    const run = (specs) => {
      writeFileSync(resultsFile, report(specs));
      return spawnSync(process.execPath, [resolve('scripts/site/summarize_rendering.mjs')], {
        encoding: 'utf8',
        env: {
          ...process.env, RESULTS_FILE: resultsFile, GITHUB_STEP_SUMMARY: summaryFile,
          SITE_DIRECTORY: site, SOURCE_SHA: sourceSha, BUILD_OUTCOME: 'success', SMOKE_OUTCOME: 'success'
        }
      });
    };
    assert.equal(run(expectedSpecs(['/'])).status, 0);
    assert.equal(run([spec(smoke('/'))]).status, 1);
    assert.match(readFileSync(summaryFile, 'utf8'), /Missing case/);
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});
