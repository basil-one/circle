import assert from 'node:assert/strict';
import test from 'node:test';
import { getFlags } from 'lighthouse/cli/cli-flags.js';
import { assertLighthouseAnalyticsEvidence, buildLighthouseArgs } from '../../scripts/site/measure_performance.mjs';
import { analyticsBlockPatterns } from '../../scripts/site/performance_policy.mjs';

const url = 'http://127.0.0.1:4000/';
const outputPath = '/tmp/performance-report.json';

test('Lighthouse parses every repeated analytics block option for both profiles', () => {
  const collection = [
    '*google-analytics.com/*/collect*',
    '*google-analytics.com/collect*',
    '*://www.google.com/g/collect*',
    '*://www.googletagmanager.com/td*'
  ];
  const contexts = [
    ['full-experience', collection],
    ['pr-controlled', [
      ...collection,
      '*googletagmanager.com/*',
      '*google-analytics.com/*',
      '*doubleclick.net/*'
    ]]
  ];
  for (const [measurementContext, expected] of contexts) {
    for (const formFactor of ['mobile', 'desktop']) {
      const args = buildLighthouseArgs({ url, outputPath, formFactor, measurementContext });
      const flags = getFlags(args, { noExitOnFailure: true });
      assert.deepEqual(flags.blockedUrlPatterns, expected);
      assert.equal(args.filter((argument) => argument === '--blocked-url-patterns').length, expected.length);
      assert.equal(flags._[0], url);
      assert.equal(flags.outputPath, outputPath);
      assert.equal(flags.preset, formFactor === 'desktop' ? 'desktop' : undefined);
    }
  }
});

test('rejects unknown contexts and profiles before running Lighthouse', () => {
  assert.throws(
    () => buildLighthouseArgs({ url, outputPath, formFactor: 'mobile', measurementContext: 'unknown' }),
    /Unknown performance measurement context/
  );
  assert.throws(
    () => buildLighthouseArgs({ url, outputPath, formFactor: 'tablet', measurementContext: 'pr-controlled' }),
    /Unknown Lighthouse form factor/
  );
});

test('requires the effective block settings and checks actual collection requests in both contexts', () => {
  for (const context of ['full-experience', 'pr-controlled']) {
    const patterns = analyticsBlockPatterns(context);
    const request = (url, statusCode = -1, transferSize = 0) => ({ url, statusCode, transferSize, finished: true });
    const report = (items, blockedUrlPatterns = patterns) => ({
      configSettings: { blockedUrlPatterns },
      audits: { 'network-requests': { details: { items } } }
    });
    const tag = request('https://www.googletagmanager.com/gtag/js', context === 'full-experience' ? 200 : -1);
    const endpoints = [
      'https://www.google.com/g/collect?v=2',
      'https://www.google-analytics.com/g/collect?v=2',
      'https://region1.google-analytics.com/collect?v=2',
      'https://www.googletagmanager.com/td?v=2'
    ];
    assertLighthouseAnalyticsEvidence(report([tag, ...endpoints.map((url) => request(url))]), patterns, '/');
    assertLighthouseAnalyticsEvidence(report([tag]), patterns, '/');
    assert.throws(() => assertLighthouseAnalyticsEvidence(report([tag], patterns.slice(1)), patterns, '/'),
      /unexpected analytics block settings/);
    assert.throws(() => assertLighthouseAnalyticsEvidence(report(undefined), patterns, '/'),
      /missing network request evidence/);
    for (const url of endpoints) {
      assert.throws(() => assertLighthouseAnalyticsEvidence(report([tag, request(url, 204, 270)]), patterns, '/'),
        /could not verify blocking/);
    }
  }
});
