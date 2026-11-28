import assert from 'node:assert/strict';
import test from 'node:test';
import { getFlags } from 'lighthouse/cli/cli-flags.js';
import { buildLighthouseArgs } from '../../scripts/site/measure_performance.mjs';

const url = 'http://127.0.0.1:4000/';
const outputPath = '/tmp/performance-report.json';

test('Lighthouse parses every repeated analytics block option for both profiles', () => {
  const collection = '*google-analytics.com/*/collect*';
  const contexts = [
    ['full-experience', [collection]],
    ['pr-controlled', [
      collection,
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
