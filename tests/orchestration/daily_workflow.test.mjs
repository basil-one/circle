import assert from 'node:assert/strict';
import { readdir, readFile } from 'node:fs/promises';
import test from 'node:test';

const workflowDirectory = new URL('../../.github/workflows/', import.meta.url);
const performanceWorkflow = new URL('site-performance-integrity.yml', workflowDirectory);

function performanceSteps(workflow) {
  const [job, ...steps] = workflow.split(/^      - /m);
  return {
    job,
    byId: new Map(steps.flatMap((step) => {
      const id = step.match(/^        id: (\w+)$/m)?.[1];
      return id ? [[id, step]] : [];
    }))
  };
}

function confirmationDiagnostics(workflow) {
  const { job, byId } = performanceSteps(workflow);
  const confirmation = byId.get('confirmation') ?? '';
  const measure = byId.get('measure') ?? '';
  const checks = [
    ['command', /^        run: npm run measure:performance$/m.test(confirmation)],
    ['profiles', /^          PERFORMANCE_PROFILES_JSON: \$\{\{ steps\.comparison\.outputs\.confirmation_profiles \}\}$/m.test(confirmation)],
    ['source revision', /^          GITHUB_SHA: \$\{\{ steps\.revision\.outputs\.sha \}\}$/m.test(confirmation)],
    ['trigger', /^        if: .*steps\.comparison\.outputs\.confirmation_required == 'true'$/m.test(confirmation)],
    ['shared context',
      /^    env:\n      PERFORMANCE_CONTEXT: \$\{\{ github\.event_name == 'pull_request' && 'pr-controlled' \|\| inputs\.measurement_context \|\| 'full-experience' \}\}$/m.test(job)
      && [measure, confirmation].every((step) => !/^\s+PERFORMANCE_(CONTEXT|REFERENCE_PATH):/m.test(step))]
  ];
  return checks.filter(([, valid]) => !valid).map(([check]) => check);
}

const children = [
  ['common-code-quality.yml', 'common-code-quality'],
  ['common-coherence-integrity.yml', 'common-coherence-integrity'],
  ['common-dependency-security.yml', 'common-dependency-security'],
  ['site-build-integrity.yml', 'site-build-integrity'],
  ['site-link-integrity.yml', 'site-link-integrity'],
  ['site-seo-integrity.yml', 'site-seo-integrity'],
  ['site-rendering-integrity.yml', 'site-rendering-integrity'],
  ['site-performance-integrity.yml', 'site-performance-integrity'],
  ['paper-build-integrity.yml', 'paper-build-integrity'],
  ['paper-content-integrity.yml', 'paper-content-integrity'],
  ['paper-link-integrity.yml', 'paper-link-integrity'],
  ['paper-rendering-integrity.yml', 'paper-rendering-integrity'],
  ['paper-publication-integrity.yml', 'paper-publication-integrity']
];

test('one daily workflow owns the schedule and calls all thirteen reusable checks', async () => {
  const files = await readdir(workflowDirectory);
  const scheduled = [];
  for (const file of files.filter((name) => name.endsWith('.yml'))) {
    const yaml = await readFile(new URL(file, workflowDirectory), 'utf8');
    if (/^  schedule:/m.test(yaml)) scheduled.push(file);
  }
  assert.deepEqual(scheduled, ['quality-pulse.yml']);

  const orchestrator = await readFile(new URL('quality-pulse.yml', workflowDirectory), 'utf8');
  assert.match(orchestrator, /cron: '17 3 \* \* \*'/);
  assert.match(orchestrator, /^  workflow_dispatch:$/m);
  const jobIds = [...orchestrator.split('\njobs:\n')[1].matchAll(/^  ([a-z][a-z0-9-]+):$/gm)]
    .map(([, jobId]) => jobId).filter((jobId) => jobId !== 'pulse');
  assert.deepEqual(jobIds, children.map(([, jobId]) => jobId));
  for (const [file, jobId] of children) {
    assert.equal(file.replace(/\.yml$/, ''), jobId, `${file} uses its filename stem as the Pulse job ID`);
    const child = await readFile(new URL(file, workflowDirectory), 'utf8');
    assert.match(child, /^  workflow_call:\s*$/m, `${file} can be called`);
    assert.doesNotMatch(child, /^  schedule:$/m, `${file} has no independent daily schedule`);
    assert.match(orchestrator, new RegExp(`^  ${jobId}:\\n(?:    name: .+\\n)?    uses: \\.\\/\\.github\\/workflows\\/${file}$`, 'm'));
  }
});

test('Pulse waits for every substantive result and preserves least-privilege permissions', async () => {
  const orchestrator = await readFile(new URL('quality-pulse.yml', workflowDirectory), 'utf8');
  const pulse = orchestrator.slice(orchestrator.indexOf('\n  pulse:\n'));
  assert.match(pulse, /if: \$\{\{ always\(\) && !cancelled\(\) \}\}/);
  const needs = [...pulse.matchAll(/^      - ([a-z][a-z0-9-]+)$/gm)].map(([, jobId]) => jobId);
  assert.deepEqual(needs, children.map(([, jobId]) => jobId));
  assert.match(pulse, /PULSE_RESULTS_JSON: \$\{\{ toJSON\(needs\) \}\}/);
  assert.match(pulse, /actions: read/);
  assert.match(pulse, /contents: read/);
  assert.match(orchestrator, /common-dependency-security:\n(?:    name: .+\n)?    uses: \.\/\.github\/workflows\/common-dependency-security\.yml\n    permissions:\n      contents: read\n      vulnerability-alerts: read/);
  assert.match(orchestrator, /common-coherence-integrity:\n(?:    name: .+\n)?    uses: \.\/\.github\/workflows\/common-coherence-integrity\.yml\n    permissions:\n      contents: read/);
  assert.match(orchestrator, /site-performance-integrity:\n(?:    name: .+\n)?    uses: \.\/\.github\/workflows\/site-performance-integrity\.yml\n    with:\n      caller_event_name: \$\{\{ github\.event_name \}\}\n    permissions:\n      actions: read\n      contents: read/);
  assert.match(orchestrator, /paper-publication-integrity:\n(?:    name: .+\n)?    uses: \.\/\.github\/workflows\/paper-publication-integrity\.yml\n    permissions:\n      contents: read\n      pull-requests: read/);
  assert.match(orchestrator, /group: daily-quality-\$\{\{ github\.ref \}\}\n  cancel-in-progress: false/);
  for (const [file, group] of [
    ['site-performance-integrity.yml', 'site-performance-integrity'],
    ['site-rendering-integrity.yml', 'site-rendering-integrity']
  ]) {
    const yaml = await readFile(new URL(file, workflowDirectory), 'utf8');
    assert.match(yaml, new RegExp(
      `group: ${group}-\\$\\{\\{ github\\.workflow \\}\\}-\\$\\{\\{ github\\.ref \\}\\}\\n  cancel-in-progress: true`
    ));
  }
});

test('publication audit is read-only, independently callable, and preserves its evidence outputs', async () => {
  const yaml = await readFile(new URL('paper-publication-integrity.yml', workflowDirectory), 'utf8');
  assert.match(yaml, /^  workflow_dispatch:$/m);
  assert.doesNotMatch(yaml, /^  pull_request:$/m);
  assert.match(yaml, /name: "Paper: Publication Integrity"/);
  assert.match(yaml, /permissions:\n  contents: read\n  pull-requests: read/);
  assert.doesNotMatch(yaml, /^\s+ref:/m);
  assert.match(yaml, /validator_sha: \$\{\{ steps\.checkout\.outputs\.commit \}\}/);
  assert.match(yaml, /fetch-depth: 0\n          persist-credentials: false/);
  assert.match(yaml, /refs\/heads\/main:refs\/remotes\/origin\/main/);
  assert.match(yaml, /python3 -m scripts\.paper\.publication_integrity/);
  for (const output of ['status', 'detail', 'main_sha', 'validator_sha']) {
    assert.match(yaml, new RegExp(`value: \\$\\{\\{ jobs\\.paper-publication-integrity\\.outputs\\.${output} \\}\\}`));
  }
  assert.match(yaml, /test "\$STATUS" = passed/);
  assert.doesNotMatch(yaml, /build-paper-pdf|upload-artifact|contents: write|ref: main\n/);
});

test('Performance Integrity confirms only affected profiles and enforces the final result', async () => {
  const performance = await readFile(performanceWorkflow, 'utf8');
  const { byId } = performanceSteps(performance);
  assert.match(performance, /workflow_dispatch:\n    inputs:\n      measurement_context:[\s\S]*?default: full-experience\n        options:\n          - full-experience\n          - pr-controlled/);
  assert.doesNotMatch(performance.split('  workflow_call:')[1].split('\npermissions:')[0], /measurement_context:/);
  assert.match(byId.get('revision'), /"\$GITHUB_EVENT_NAME" == workflow_dispatch && "\$PERFORMANCE_CONTEXT" == pr-controlled && "\$GITHUB_REF" != refs\/heads\/main/);
  assert.match(byId.get('history'), /if: env.PERFORMANCE_CONTEXT == 'full-experience'/);
  assert.match(byId.get('cli'), /run: npm run test:performance-cli/);
  assert.match(byId.get('comparison'), /^        run: node scripts\/site\/compare_performance\.mjs$/m);
  assert.deepEqual(confirmationDiagnostics(performance), []);
  assert.match(byId.get('confirmation'), /PERFORMANCE_REPORT_DIR: \$\{\{ runner\.temp \}\}\/performance-confirmation-reports/);
  assert.match(byId.get('evaluation'), /^        run: node scripts\/site\/compare_performance\.mjs --finalize$/m);
  assert.match(byId.get('evaluation'), /PERFORMANCE_CONFIRMATION_REPORT_DIR: \$\{\{ runner\.temp \}\}\/performance-confirmation-reports/);
  assert.match(byId.get('confirmation_upload'), /name: performance-confirmation-reports/);
  assert.match(byId.get('summary_artifact'), /performance-reports\/performance-summary\.json\n +\$\{\{ runner\.temp \}\}\/performance-reports\/performance-comparison\.json/);
  assert.doesNotMatch(byId.get('summary_artifact'), /performance-confirmation-reports/);
});

test('a wrong confirmation revision fails even when initial measurement uses the correct revision', async () => {
  const performance = await readFile(performanceWorkflow, 'utf8');
  const confirmation = performanceSteps(performance).byId.get('confirmation');
  const wrongSource = confirmation.replace('steps.revision.outputs.sha', 'steps.checkout.outputs.commit');

  assert.deepEqual(confirmationDiagnostics(performance.replace(confirmation, wrongSource)), ['source revision']);
});
