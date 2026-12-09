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
    attempts: 4, completed: 2, timeouts: 1, other_errors: 1,
    ui_ms: { mean: 20, median: 20, max: 30 },
  });
});

test('a failed run has no fabricated successful latency', () => {
  const { summarizeAttempts } = require('./dialogue-feedback.cjs');
  assert.deepEqual(summarizeAttempts([
    { outcome: 'http_error', http_status: 502 },
    { outcome: 'browser_error' },
  ]), {
    attempts: 2, completed: 0, timeouts: 0, other_errors: 2,
    ui_ms: { mean: null, median: null, max: null },
  });
});
