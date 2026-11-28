import { appendFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { isCompleteSummary } from '../site/compare_performance.mjs';
import {
  formatPerformanceValue,
  performanceBudgets,
  performanceMeasurementContexts,
  summaryMeasurementContext
} from '../site/performance_policy.mjs';

const dimensions = [
  ['common-code-quality', 'Common: Code Quality'],
  ['common-coherence-integrity', 'Common: Coherence Integrity'],
  ['common-dependency-security', 'Common: Dependency Security'],
  ['site-build-integrity', 'Site: Build Integrity'],
  ['site-link-integrity', 'Site: Link Integrity'],
  ['site-seo-integrity', 'Site: SEO Integrity'],
  ['site-rendering-integrity', 'Site: Rendering Integrity'],
  ['site-performance-integrity', 'Site: Performance Integrity'],
  ['paper-build-integrity', 'Paper: Build Integrity'],
  ['paper-content-integrity', 'Paper: Content Integrity'],
  ['paper-link-integrity', 'Paper: Link Integrity'],
  ['paper-rendering-integrity', 'Paper: Rendering Integrity'],
  ['paper-publication-integrity', 'Paper: Publication Integrity']
];

function performancePolicyFailureDetail(policy) {
  if (!policy) return undefined;
  if (['incomplete', 'confirmation-required', 'pending'].includes(policy.status)) {
    const reason = typeof policy.confirmationReason === 'string'
      ? policy.confirmationReason
      : 'required confirmation evidence is unavailable';
    return `Performance confirmation incomplete (${reason}); no pass is inferred. Rerun the check to obtain complete confirmation evidence.`;
  }
  if (policy.status === 'passed') {
    return 'The policy evidence reports no confirmed violation, but the performance job failed in another required operation. Inspect the failed step and rerun Performance Integrity.';
  }
  if (policy.status !== 'failed') {
    return 'Performance policy outcome is missing or unrecognized.';
  }
  const violations = policy.confirmedViolations;
  const validViolations = Array.isArray(violations) &&
    violations.length > 0 &&
    violations.every((violation) => {
      const metricAllowed = Object.hasOwn(
        performanceBudgets[violation?.formFactor] ?? {},
        violation?.metric
      );
      if (
        typeof violation?.route !== 'string' ||
        !metricAllowed ||
        !Number.isFinite(violation.value) ||
        !Number.isFinite(violation.confirmationValue)
      ) return false;
      if (violation.criterion === 'absolute') return Number.isFinite(violation.limit);
      return violation.criterion === 'reference-deterioration' &&
        violation.metric === 'largest-contentful-paint' &&
        Number.isFinite(violation.referenceValue) &&
        Number.isFinite(violation.delta) &&
        Number.isFinite(violation.deltaPercentage);
    });
  if (!validViolations) {
    return 'Performance policy evidence is incomplete: the job failed without a valid confirmed-violation record. Inspect the linked run and rerun if confirmation evidence is missing.';
  }
  const findings = violations.slice(0, 3).map((violation) => {
    const profile = `\`${violation.route}\`/${violation.formFactor}`;
    const initial = formatPerformanceValue(violation.metric, violation.value);
    const confirmation = formatPerformanceValue(violation.metric, violation.confirmationValue);
    if (violation.criterion === 'absolute') {
      return `${profile} ${violation.metric}: ${initial} initially, ${confirmation} confirmed vs ${formatPerformanceValue(violation.metric, violation.limit)} limit`;
    }
    return `${profile} LCP: ${initial} initially, ${confirmation} confirmed vs reference ${formatPerformanceValue(violation.metric, violation.referenceValue)} (Δ ${formatPerformanceValue(violation.metric, violation.delta)}, ${violation.deltaPercentage > 0 ? '+' : ''}${violation.deltaPercentage.toFixed(1)}%)`;
  });
  return `Confirmed performance violation(s): ${findings.join('; ')}. Next step: correct the affected route/profile and rerun Performance Integrity.`;
}

function describePerformanceComparison(comparison) {
  if (!comparison) {
    return 'fixed reference: unknown; rolling baseline: unknown';
  }
  const fixed = comparison.fixedReference;
  const fixedState = fixed?.available === true
    ? 'available'
    : typeof fixed?.reason !== 'string'
      ? 'unknown'
      : /different tool|runner environment/i.test(fixed.reason)
        ? 'incompatible'
        : /no (?:versioned successful|complete reviewed successful) main reference/i.test(fixed.reason)
          ? 'pending'
          : 'unknown';
  const rollingState = rollingBaselineState(comparison.history ?? {});
  return `Fixed reference: ${fixedState}; rolling baseline: ${rollingState}`;
}

function rollingBaselineState(history) {
  const validCounts = Number.isInteger(history.availableDailySamples) &&
    Number.isInteger(history.requiredDailySamples) &&
    history.requiredDailySamples === 28 &&
    history.availableDailySamples >= 0 &&
    history.availableDailySamples <= history.requiredDailySamples;
  if (!validCounts) return 'unknown';
  if (history.status === 'available') {
    return history.availableDailySamples === 28 ? 'available 28/28' : 'unknown';
  }
  if (['collecting_history', 'collecting'].includes(history.status)) {
    return history.availableDailySamples < 28
      ? `collecting ${history.availableDailySamples}/28`
      : 'unknown';
  }
  if (history.status === 'unavailable') {
    return history.availableDailySamples === 0 ? 'unavailable' : 'unknown';
  }
  return 'unknown';
}

function isPerformanceComparison(value) {
  return Boolean(value?.schemaVersion === 1 &&
    (value.measurementContext === undefined || value.measurementContext === performanceMeasurementContexts.full) &&
    value.fixedReference &&
    typeof value.fixedReference === 'object' &&
    value.history &&
    typeof value.history === 'object' &&
    Array.isArray(value.comparisons));
}

function formatTrendDelta(delta) {
  if (!delta || typeof delta !== 'object') return '—';
  const absolute = Number.isFinite(delta.absolute)
    ? `${delta.absolute > 0 ? '+' : ''}${Math.abs(delta.absolute) >= 1_000
      ? `${(delta.absolute / 1_000).toFixed(2)} s`
      : `${Math.round(delta.absolute)} ms`}`
    : undefined;
  const percentage = Number.isFinite(delta.percentage)
    ? `(${delta.percentage > 0 ? '+' : ''}${delta.percentage.toFixed(1)}%)`
    : undefined;
  return [absolute, percentage].filter(Boolean).join(' ') || '—';
}

function homepageTrendRows(comparison) {
  const fixedAvailable = comparison.fixedReference.available === true;
  const rollingAvailable = rollingBaselineState(comparison.history) === 'available 28/28';
  const measures = [
    ['mobile', 'largest-contentful-paint', 'Mobile LCP'],
    ['mobile', 'total-blocking-time', 'Mobile TBT'],
    ['desktop', 'largest-contentful-paint', 'Desktop LCP']
  ];
  return measures.flatMap(([formFactor, metric, label]) => {
    const result = comparison.comparisons.find(
      (item) => item?.route === '/' && String(item.formFactor).toLowerCase() === formFactor
    );
    if (!result || !Object.hasOwn(result.deltas ?? {}, metric)) return [];
    return [{
      label,
      fixed: fixedAvailable ? formatTrendDelta(result.deltas?.[metric]?.fixed) : '—',
      rolling: rollingAvailable ? formatTrendDelta(result.deltas?.[metric]?.rolling) : '—'
    }];
  });
}

const successfulStates = ['passed', 'advisory'];
const statuses = {
  passed: 'Passed', advisory: 'Advisory', failed: 'Failed', unknown: 'Unknown',
  missing: 'Missing', skipped: 'Skipped', cancelled: 'Cancelled',
  incomplete: 'Incomplete', pending: 'Publication pending'
};

function jobResult(job) {
  if (!job) return { state: 'missing', detail: 'No result from the job in this cycle.' };
  switch (job.result) {
    case 'success': return { state: 'passed' };
    case 'failure': return { state: 'failed', detail: 'Inspect the failed job.' };
    case 'skipped': return { state: 'skipped', detail: 'Confirm the skip was intentional.' };
    case 'cancelled': return { state: 'cancelled', detail: 'Rerun the incomplete check.' };
    default: return { state: 'unknown', detail: 'Job outcome is unrecognized.' };
  }
}

function validText(text, limit) {
  return typeof text === 'string' && text.trim().length > 0 && text.length <= limit;
}

function validSha(value) {
  return typeof value === 'string' && /^(?:[0-9a-f]{40}|[0-9a-f]{64})$/.test(value);
}

function publicationResult(job, result, revision) {
  const { status, detail, main_sha: mainSha, validator_sha: validatorSha } = job?.outputs ?? {};
  const detailAvailable = validText(detail, 1000) && !/[\x00-\x1f\x7f]/.test(detail);
  const sameRevision = validSha(mainSha) && validSha(validatorSha) && validatorSha === revision;
  const provenance = sameRevision
    ? `Published main: \`${mainSha}\`.`
    : 'Publication revision provenance is unavailable or inconsistent.';
  if (status === 'failed') {
    const qualifier = job.result === 'failure' ? '' : ' Job outcome is incomplete or contradicts the validator.';
    return {
      state: 'failed',
      detail: `${detailAvailable ? detail : 'The validator reported a publication defect.'} ${provenance}${qualifier}`
    };
  }
  if (status === 'pending' && result.state === 'failed' && detailAvailable && sameRevision) {
    return {
      state: 'pending',
      detail: `${detail} ${provenance} Review the release PR and resume the same version through Release Publish.`
    };
  }
  if (status === 'passed' && result.state === 'passed' && detailAvailable && sameRevision) {
    return { state: 'passed', detail: `${detail} ${provenance}` };
  }
  if (status === 'pending' || ['passed', 'failed'].includes(result.state)) {
    return {
      state: 'unknown',
      detail: 'Publication outcome, detail or revision provenance could not be verified. Inspect the validator job.'
    };
  }
  return result;
}

function linkResult(job, result) {
  const status = job?.outputs?.status;
  if (status === 'failure') {
    return {
      state: 'failed',
      detail: 'Confirmed link defects. Inspect the audit report.' +
        (job.result === 'cancelled' ? ' The job was cancelled after the audit.'
          : job.result !== 'failure' ? ' Job and audit outcomes disagree.' : '')
    };
  }
  if (result.state === 'passed' && status === 'success') return result;
  if (result.state === 'passed' && status === 'advisory') {
    return { state: 'advisory', detail: 'Review uncertain external responses in the audit report.' };
  }
  if (result.state === 'failed' && [undefined, '', 'incomplete'].includes(status)) {
    return { state: 'incomplete', detail: 'Link evidence is incomplete. Inspect the job and rerun.' };
  }
  return ['passed', 'failed'].includes(result.state)
    ? { state: 'unknown', detail: 'Job and link-audit outcomes are missing or disagree.' }
    : result;
}

async function readArtifact({
  apiUrl, repository, token, runId, branch, validatorRevision, fetchImpl, unzipImpl
}, name, fileNames = [`${name}.json`]) {
  if (!token) throw new Error('GitHub Actions read token is unavailable');
  const headers = {
    Accept: 'application/vnd.github+json',
    Authorization: ['Bearer', token].join(' '),
    'X-GitHub-Api-Version': '2022-11-28'
  };
  const endpoint = new URL(`/repos/${repository}/actions/runs/${runId}/artifacts`, apiUrl);
  endpoint.search = new URLSearchParams({ name, per_page: '100' });
  const list = await fetchImpl(endpoint, { headers, signal: AbortSignal.timeout(15_000) });
  if (!list.ok) throw new Error(`Artifacts API returned HTTP ${list.status}`);
  const { artifacts } = await list.json();
  if (!Array.isArray(artifacts)) throw new Error('Artifacts API returned an unreadable artifact list');
  const matches = artifacts.filter((item) => item?.name === name && item.expired === false);
  if (matches.length !== 1 || !Number.isSafeInteger(matches[0].id) || matches[0].id < 1) {
    throw new Error(`${name} artifact is missing, expired or ambiguous`);
  }
  const { id, workflow_run: source } = matches[0];
  if (source && (
    String(source.id) !== String(runId) ||
    source.head_branch !== branch ||
    source.head_sha !== validatorRevision
  )) {
    throw new Error(`${name} artifact came from a different cycle, branch or revision`);
  }
  const artifactUrl = `https://github.com/${repository}/actions/runs/${runId}/artifacts/${id}`;
  if (!fileNames.length) return { artifactUrl };

  const archiveLimit = 10 * 1024 * 1024;
  const download = await fetchImpl(new URL(`/repos/${repository}/actions/artifacts/${id}/zip`, apiUrl), {
    headers, signal: AbortSignal.timeout(30_000)
  });
  if (!download.ok) throw new Error(`${name} download returned HTTP ${download.status}`);
  const archive = Buffer.from(await download.arrayBuffer());
  if (archive.length > archiveLimit) throw new Error(`${name} archive exceeded 10 MB`);
  const directory = mkdtempSync(join(tmpdir(), 'circle-quality-pulse-'));
  try {
    const path = join(directory, `${name}.zip`);
    writeFileSync(path, archive);
    const files = fileNames.map((fileName) => JSON.parse(unzipImpl('unzip', ['-p', path, fileName], {
      encoding: 'utf8', maxBuffer: 1_000_000, stdio: ['ignore', 'pipe', 'ignore']
    })));
    return { artifactUrl, files };
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
}

function unavailable(result, detail) {
  return {
    ...result,
    state: successfulStates.includes(result.state) ? 'unknown' : result.state,
    detail: [successfulStates.includes(result.state) ? undefined : result.detail, detail]
      .filter(Boolean).join(' ')
  };
}

async function dependencyResult(result, cycle) {
  if (!['passed', 'failed'].includes(result.state)) return result;
  try {
    const { artifactUrl, files: [posture] } = await readArtifact(cycle, 'dependency-posture');
    const detail = validText(posture?.detail, 2000) ? posture.detail : undefined;
    switch (posture?.status) {
      case 'passed': return {
        ...result, artifactUrl,
        detail: result.detail ?? 'No open Dependabot alerts met the review threshold.'
      };
      case 'review': return { state: 'failed', artifactUrl, detail: detail ?? 'Review the Dependabot findings.' };
      case 'unknown': return { state: 'unknown', artifactUrl, detail: detail ?? 'Dependency posture is unavailable.' };
      default: throw new Error('invalid posture outcome');
    }
  } catch (error) {
    return unavailable(result, `Dependency posture unavailable (${error.message}).`);
  }
}

async function performanceResult(result, cycle) {
  if (!['passed', 'failed'].includes(result.state)) return result;
  try {
    const { artifactUrl, files: [comparison, summary] } = await readArtifact(
      cycle, 'performance-summary', ['performance-comparison.json', 'performance-summary.json']
    );
    if (
      !isPerformanceComparison(comparison) ||
      !isCompleteSummary(summary) ||
      summaryMeasurementContext(summary) !== performanceMeasurementContexts.full ||
      summary.source?.eventName !== cycle.eventName ||
      summary.source?.branch !== cycle.branch ||
      !validSha(cycle.validatorRevision) || summary.source?.sha !== cycle.validatorRevision ||
      String(summary.source?.runId) !== String(cycle.runId)
    ) throw new Error('context or cycle provenance does not match');
    const measurementDate = summary.capturedAt?.slice(0, 10);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(measurementDate ?? '')) {
      throw new Error('measurement date is unavailable');
    }

    if (result.state === 'failed' || comparison.policy?.status === 'failed') {
      return {
        state: 'failed', artifactUrl,
        detail: performancePolicyFailureDetail(comparison.policy) ??
          'The check failed without a structured policy outcome. Inspect the failed step.'
      };
    }
    if (comparison.policy?.status !== 'passed') {
      throw new Error('the final performance assessment did not establish a pass');
    }
    return { ...result, artifactUrl, comparison, measurementDate };
  } catch (error) {
    return unavailable(result, `Performance evidence unavailable (${error.message}). Inspect the measurement or confirmation step.`);
  }
}

const reportStatus = { success: 'passed', failure: 'failed', advisory: 'advisory', incomplete: 'incomplete' };

function paperOutcome(job, result, link) {
  const status = job.outputs?.status;
  if (status === 'failure' && ['failed', 'cancelled'].includes(result.state)) {
    return { state: 'failed',
      detail: `The validator found a defect.${result.state === 'cancelled' ? ' The job was cancelled.' : ''}` };
  }
  if (result.state === 'passed' && status === 'success') return result;
  if (result.state === 'passed' && status === 'advisory' && link) return { state: 'advisory' };
  if (result.state === 'failed' && [undefined, '', 'success', 'incomplete', ...(link ? ['advisory'] : [])].includes(status)) {
    return { state: 'incomplete', detail: 'Verification did not complete. Check the build, validator and report steps.' };
  }
  return ['passed', 'failed'].includes(result.state)
    ? { state: 'unknown', detail: 'Job and validator outcomes are missing or disagree.' }
    : result;
}

async function paperResult(id, job, result, cycle) {
  if (!job || ['skipped', 'missing'].includes(result.state)) return result;
  const status = job.outputs?.status;
  const link = id === 'paper-link-integrity';
  const name = id.replace(/-integrity$/, '-report');
  const outcome = paperOutcome(job, result, link);
  const expected = Object.hasOwn(reportStatus, status) ? reportStatus[status] : undefined;
  if (!expected && !['failed', 'cancelled'].includes(result.state)) return outcome;
  try {
    const { artifactUrl, files: [report] } = await readArtifact(cycle, name);
    if (
      !['passed', 'failed', 'incomplete', 'advisory'].includes(report?.status) ||
      !Array.isArray(report.findings) || report.findings.length > 100 ||
      !report.findings.every((finding) => validText(finding, 2000)) ||
      ((report.status === 'passed') !== (report.findings.length === 0))
    ) throw new Error('malformed validator report');

    const confirmedFailure = report.status === 'failed' &&
      (['failed', 'cancelled'].includes(result.state) || status === 'failure');
    if (report.status !== expected && !confirmedFailure) throw new Error('report disagrees with the validator');
    if (confirmedFailure) {
      outcome.state = 'failed';
      outcome.detail = result.state === 'cancelled'
        ? 'The report confirms a defect before the job was cancelled.'
        : status !== 'failure' || job.result === 'success'
          ? 'The report confirms a defect despite the job or validator outcome.'
          : undefined;
    }
    const findings = report.findings.slice(0, 3);
    const incomplete = report.findings.slice(3).find((finding) => /\bincomplete\b/i.test(finding));
    if (incomplete) findings.push(incomplete);
    return {
      ...outcome, artifactUrl,
      detail: [outcome.detail, ...findings].filter(Boolean).join(' ')
    };
  } catch (error) {
    return unavailable(outcome, `Validator report unavailable (${error.message}).`);
  }
}

async function dimensionResult(id, job, cycle) {
  const result = jobResult(job);
  switch (id) {
    case 'common-dependency-security': return dependencyResult(result, cycle);
    case 'site-link-integrity': return linkResult(job, result);
    case 'site-performance-integrity': return performanceResult(result, cycle);
    case 'paper-publication-integrity': return publicationResult(job, result, cycle.validatorRevision);
    case 'paper-content-integrity':
    case 'paper-link-integrity':
    case 'paper-rendering-integrity': return paperResult(id, job, result, cycle);
    case 'paper-build-integrity':
      if (result.state === 'passed') {
        try {
          return { ...result, ...await readArtifact(cycle, 'circle3-paper-preview', []) };
        } catch (error) {
          return unavailable(result, `PDF preview unavailable (${error.message}).`);
        }
      }
  }
  return result;
}

function renderPulse(results, { runUrl, eventName, branch, validatorRevision }) {
  const passed = results.filter((item) => item.state === 'passed').length;
  const advisories = results.filter((item) => item.state === 'advisory').length;
  const attention = results.length - passed - advisories;
  const outcome = attention ? `Review required for ${attention} of ${results.length} checks.`
    : advisories ? `Cycle passed with ${advisories} advisory checks.`
      : `All ${passed} checks passed.`;
  const cell = (value) => String(value ?? '—').replace(/[\r\n]+/g, ' ').replaceAll('|', '\\|');
  const lines = [
    '# Quality Pulse', '',
    `[Cycle](${runUrl}) · ${eventName} on \`${branch}\` · revision \`${validatorRevision ?? 'unavailable'}\``,
    '', `**${outcome}**`, '',
    '| Check | Outcome | Evidence and findings |',
    '| --- | --- | --- |'
  ];
  for (const item of results) {
    const evidence = [item.detail, item.artifactUrl && `[Artifact](${item.artifactUrl})`].filter(Boolean);
    lines.push(`| ${item.name} | ${statuses[item.state]} | ${cell(evidence.join(' · ') || '—')} |`);
  }

  const performance = results.find((item) => item.id === 'site-performance-integrity');
  if (performance?.comparison) {
    const { comparison, measurementDate } = performance;
    const fixed = comparison.fixedReference.runUrl;
    const fixedSource = comparison.fixedReference.available && fixed ? ` · [Fixed reference run](${fixed})` : '';
    lines.push(
      '', '## Performance trends', '',
      `Full-experience homepage, ${measurementDate} UTC. ${describePerformanceComparison(comparison)}${fixedSource}.`,
      'Positive deltas mean higher values. Rolling history is informational.', '',
      '| Measure | Fixed Δ | Rolling Δ |', '| --- | --- | --- |'
    );
    const rows = homepageTrendRows(comparison);
    if (!rows.length) lines.push('| Homepage metrics | — | — |');
    for (const row of rows) lines.push(`| ${row.label} | ${row.fixed} | ${row.rolling} |`);
  }
  return `${lines.join('\n')}\n`;
}

async function buildOrchestratedPulse({
  needs = {}, eventName = 'schedule', branch = 'main', fetchImpl = fetch,
  unzipImpl = execFileSync, ...options
}) {
  const cycle = { ...options, eventName, branch, fetchImpl, unzipImpl };
  const results = await Promise.all(dimensions.map(async ([id, name]) => ({
    id, name, ...await dimensionResult(id, needs?.[id], cycle)
  })));
  return {
    results,
    markdown: renderPulse(results, cycle),
    successful: results.every((item) => successfulStates.includes(item.state))
  };
}

async function main() {
  const pulse = await buildOrchestratedPulse({
    apiUrl: process.env.GITHUB_API_URL ?? 'https://api.github.com',
    repository: process.env.GITHUB_REPOSITORY,
    token: process.env.GITHUB_TOKEN,
    needs: JSON.parse(process.env.PULSE_RESULTS_JSON ?? '{}'),
    runId: process.env.PULSE_RUN_ID,
    runUrl: process.env.PULSE_RUN_URL,
    eventName: process.env.PULSE_EVENT_NAME,
    branch: process.env.PULSE_RUN_BRANCH,
    validatorRevision: process.env.PULSE_VALIDATOR_REVISION
  });
  if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, pulse.markdown);
  process.stdout.write(pulse.markdown);
  if (!pulse.successful) process.exitCode = 1;
}

if (process.argv[1] && import.meta.url === new URL(`file://${process.argv[1]}`).href) {
  await main();
}

export { buildOrchestratedPulse };
