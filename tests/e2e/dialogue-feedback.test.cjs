const test = require('node:test');
const assert = require('node:assert/strict');

test('failures stay in the denominator and do not become successful latency samples', () => {
  const { summarizeAttempts } = require('./dialogue-feedback.cjs');
  assert.deepEqual(summarizeAttempts([
    { outcome: 'ok', ui_ms: 10 },
    { outcome: 'http_error', http_status: 503, ui_ms: 5 },
    { outcome: 'browser_timeout', ui_ms: 130000 },
    { outcome: 'ok', ui_ms: 30 },
  ]), {
    attempts: 4, planned: 4, attempted: 4, completed: 2, timeouts: 1,
    other_errors: 1, not_started: 0, non_success: 2,
    ui_ms: { mean: 20, median: 20, max: 30 },
  });
});

test('a failed run has no fabricated successful latency', () => {
  const { summarizeAttempts } = require('./dialogue-feedback.cjs');
  assert.deepEqual(summarizeAttempts([
    { outcome: 'http_error', http_status: 502 },
    { outcome: 'browser_error' },
  ]), {
    attempts: 2, planned: 2, attempted: 2, completed: 0, timeouts: 0,
    other_errors: 2, not_started: 0, non_success: 2,
    ui_ms: { mean: null, median: null, max: null },
  });
});

test('browser startup failure preserves every planned case without secrets', async () => {
  const fs = require('node:fs/promises');
  const os = require('node:os');
  const path = require('node:path');
  const { runFixtures } = require('./dialogue-feedback.cjs');
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'dialogue-meter-test-'));
  try {
    const output = path.join(directory, 'results.json');
    const fixtures = [1, 2].map((repetition) => ({
      id: 'synthetic', repetition, content: 'Synthetic probe.',
      token: 'SYNTHETIC_SECRET_MUST_NOT_BE_SAVED',
    }));
    const summary = await runFixtures({ fixtures, base_url: 'http://127.0.0.1' },
      'unused', output, async () => { throw new Error(fixtures[0].token); });
    const serialized = await fs.readFile(output, 'utf8');
    const saved = JSON.parse(serialized);
    assert.equal(summary.planned, 2);
    assert.equal(summary.attempted, 0);
    assert.equal(summary.non_success, 2);
    assert.equal(saved.run_error, 'browser_lifecycle_error');
    assert.deepEqual(saved.attempts.map((row) => row.outcome), ['not_started', 'not_started']);
    assert.ok(!serialized.includes(fixtures[0].token));
  } finally {
    await fs.rm(directory, { recursive: true, force: true });
  }
});

test('browser close failure retains completed and failed attempts', async () => {
  const fs = require('node:fs/promises');
  const os = require('node:os');
  const path = require('node:path');
  const { runFixtures } = require('./dialogue-feedback.cjs');
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'dialogue-meter-close-'));
  try {
    const output = path.join(directory, 'results.json');
    let navigations = 0;
    const runner = async (_, __, action) => {
      await action({
        navigate: async () => { if (++navigations > 2) throw new Error('Synthetic failure'); },
        evaluate: async () => ({ outcome: 'ok', ui_ms: 10 }),
      });
      throw new Error('Synthetic close failure');
    };
    const summary = await runFixtures({ fixtures: [{ id: 'one' }, { id: 'two' }], base_url: '' },
      'unused', output, runner);
    assert.equal(summary.planned, 2);
    assert.equal(summary.attempted, 2);
    assert.equal(summary.completed, 1);
    assert.equal(summary.other_errors, 1);
    assert.equal(summary.run_error, 'browser_lifecycle_error');
    const saved = JSON.parse(await fs.readFile(output, 'utf8'));
    assert.deepEqual(saved.attempts.map((row) => row.outcome), ['ok', 'browser_error']);
  } finally { await fs.rm(directory, { recursive: true, force: true }); }
});

test('a missing Chromium executable releases its temporary profile', async () => {
  const fs = require('node:fs/promises');
  const os = require('node:os');
  const path = require('node:path');
  const { withBrowser } = require('./dialogue-feedback.cjs');
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'dialogue-meter-missing-'));
  try {
    await assert.rejects(withBrowser(path.join(directory, 'missing-browser'), directory,
      async () => assert.fail('No browser should have started')));
    assert.deepEqual(await fs.readdir(directory), []);
  } finally { await fs.rm(directory, { recursive: true, force: true }); }
});
