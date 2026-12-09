/* Optional real-frontend checks. Use disposable synthetic fixtures only.
 * EVALUATION_FIXTURES=... EVALUATION_BROWSER=... node --test this_file
 * No provider requests: only the send response is replaced in the browser.
 */
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');
const { withBrowser, measureTurn } = require('./dialogue-feedback.cjs');

test('real frontend measures success, errors, stalled bodies and safe output', {
  skip: !process.env.EVALUATION_FIXTURES || !process.env.EVALUATION_BROWSER,
}, async (t) => {
  const { base_url, fixtures } = JSON.parse(await fs.readFile(process.env.EVALUATION_FIXTURES, 'utf8'));
  const fixture = fixtures[0];
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'dialogue-meter-browser-'));
  try {
    await withBrowser(process.env.EVALUATION_BROWSER, directory, async (page) => {
      for (const mode of ['success', 'error', 'deadline', 'stalled_body']) {
        await t.test(mode, async () => {
          await page.navigate(base_url + '/chat.html');
          await page.evaluate(({ token, user }) => {
            localStorage.setItem('linguabot-token', token);
            localStorage.setItem('linguabot-user', JSON.stringify(user));
          }, fixture);
          await page.navigate(base_url + '/chat.html?dialogue=' + fixture.dialogue_id);
          await page.evaluate(async () => {
            for (let attempt = 0; attempt < 600; attempt++) {
              if (!document.querySelector('#chat-input').disabled) return;
              await new Promise((resolve) => setTimeout(resolve, 50));
            }
            throw new Error('Synthetic conversation did not become ready');
          });
          await page.evaluate((mode) => {
            const body = mode === 'success' ? {
              user_message: { id: 100, role: 'user', content: 'Synthetic probe.', correction: null },
              assistant_message: { id: 101, role: 'assistant', content: 'Synthetic reply.' },
              internal_secret: 'SYNTHETIC_SECRET_MUST_NOT_BE_SAVED',
            } : { error: { code: 'unknown_provider_code', message: 'SYNTHETIC_SECRET_MUST_NOT_BE_SAVED' } };
            window.fetch = () => mode === 'deadline' ? new Promise(() => {})
              : mode === 'stalled_body' ? Promise.resolve(new Response(new ReadableStream({
                start(controller) { controller.enqueue(new TextEncoder().encode('{"partial":')); },
              }), { status: 503 }))
              : Promise.resolve(new Response(JSON.stringify(body), { status: mode === 'success' ? 201 : 503 }));
          }, mode);
          let watchdog;
          try {
            const observed = await Promise.race([
              measureTurn(page, 'Synthetic probe.', 500),
              new Promise((_, reject) => {
                watchdog = setTimeout(() => reject(new Error('Measurement exceeded deadline')), 3000);
              }),
            ]);
            assert.equal(observed.outcome, {
              success: 'ok', error: 'http_error', deadline: 'browser_timeout', stalled_body: 'browser_timeout',
            }[mode]);
            if (mode === 'success') assert.equal(observed.rendered_reply, 'Synthetic reply.');
            if (mode === 'error') assert.equal(observed.http_status, 503);
            assert.ok(observed.ui_ms >= 0);
            assert.ok(!JSON.stringify(observed).includes('SYNTHETIC_SECRET_MUST_NOT_BE_SAVED'));
          } finally { clearTimeout(watchdog); }
        });
      }
    });
  } finally { await fs.rm(directory, { recursive: true, force: true }); }
});
