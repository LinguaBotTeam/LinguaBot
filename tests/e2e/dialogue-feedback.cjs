/* Real browser send-to-render measurement. Requires Node 22+ and Chromium.
 * Private fixtures provide synthetic sessions; credentials never enter output.
 */
const fs = require('node:fs/promises');
const path = require('node:path');
const { spawn, spawnSync } = require('node:child_process');

function summarizeAttempts(attempts) {
  const completed = attempts.filter((row) => row.outcome === 'ok');
  const samples = completed.map((row) => row.ui_ms).sort((a, b) => a - b);
  const timeouts = attempts.filter((row) => row.outcome.endsWith('_timeout')).length;
  const notStarted = attempts.filter((row) => row.outcome === 'not_started').length;
  const middle = Math.floor(samples.length / 2);
  return {
    attempts: attempts.length,
    planned: attempts.length,
    attempted: attempts.length - notStarted,
    completed: completed.length,
    timeouts,
    other_errors: attempts.length - notStarted - completed.length - timeouts,
    not_started: notStarted,
    non_success: attempts.length - completed.length,
    ui_ms: {
      mean: samples.length ? samples.reduce((a, b) => a + b, 0) / samples.length : null,
      median: samples.length ? (samples.length % 2 ? samples[middle]
        : (samples[middle - 1] + samples[middle]) / 2) : null,
      max: samples.length ? samples[samples.length - 1] : null,
    },
  };
}

class BrowserPage {
  constructor(socket) {
    this.socket = socket;
    this.nextId = 0;
    this.pending = new Map();
    socket.addEventListener('message', (event) => {
      const message = JSON.parse(String(event.data));
      const waiter = this.pending.get(message.id);
      if (!waiter) return;
      this.pending.delete(message.id);
      clearTimeout(waiter.timer);
      if (message.error) waiter.reject(new Error(message.error.message));
      else waiter.resolve(message.result);
    });
    socket.addEventListener('close', () => {
      for (const waiter of this.pending.values()) {
        clearTimeout(waiter.timer);
        waiter.reject(new Error('Browser connection closed'));
      }
      this.pending.clear();
    });
  }

  send(method, params = {}, sessionId = this.sessionId) {
    const id = ++this.nextId;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error('Browser command deadline exceeded'));
      }, 140000);
      this.pending.set(id, { resolve, reject, timer });
      try { this.socket.send(JSON.stringify({ id, method, params, sessionId })); }
      catch {
        clearTimeout(timer);
        this.pending.delete(id);
        reject(new Error('Browser command could not be sent'));
      }
    });
  }

  async evaluate(expression, argument) {
    const source = typeof expression === 'function'
      ? `(${expression.toString()})(${JSON.stringify(argument)})` : expression;
    const result = await this.send('Runtime.evaluate', {
      expression: source, awaitPromise: true, returnByValue: true,
    });
    if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description || 'Browser evaluation failed');
    return result.result.value;
  }

  async navigate(url) {
    await this.send('Page.navigate', { url });
    for (let attempt = 0; attempt < 1200; attempt++) {
      try {
        if (await this.evaluate('document.readyState === "complete" && Boolean(window.LinguaBotAPI)')) return;
      } catch { /* Navigation replaces the execution context. */ }
      await new Promise((resolve) => setTimeout(resolve, 100));
    }
    throw new Error('Chat page did not become ready');
  }
}

async function withBrowser(binary, outputDirectory, action) {
  const directory = path.resolve(outputDirectory);
  await fs.mkdir(directory, { recursive: true });
  const profile = await fs.mkdtemp(path.join(directory, 'chromium-profile-'));
  const child = spawn(binary, [
    '--headless=new', '--remote-debugging-address=127.0.0.1', '--remote-debugging-port=0',
    '--user-data-dir=' + profile, '--no-first-run', '--no-default-browser-check',
    '--disable-background-networking', '--disable-component-update', 'about:blank',
  ], { windowsHide: true, stdio: 'ignore' });
  let startupFailed = false;
  child.on('error', () => { startupFailed = true; });
  let socket;
  try {
    let active;
    for (let attempt = 0; attempt < 100; attempt++) {
      try { active = (await fs.readFile(path.join(profile, 'DevToolsActivePort'), 'utf8')).trim().split(/\r?\n/); break; }
      catch { await new Promise((resolve) => setTimeout(resolve, 100)); }
      if (startupFailed) throw new Error('Owned Chromium did not start');
      if (child.exitCode !== null) throw new Error('Owned Chromium exited');
    }
    if (!active) throw new Error('Owned Chromium did not start');
    socket = new WebSocket(`ws://127.0.0.1:${active[0]}${active[1]}`);
    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error('Browser connection deadline exceeded')), 10000);
      socket.addEventListener('open', () => { clearTimeout(timer); resolve(); }, { once: true });
      socket.addEventListener('error', () => {
        clearTimeout(timer);
        reject(new Error('Cannot connect to owned Chromium'));
      }, { once: true });
    });
    const page = new BrowserPage(socket);
    const { targetId } = await page.send('Target.createTarget', { url: 'about:blank' }, undefined);
    const { sessionId } = await page.send('Target.attachToTarget', { targetId, flatten: true }, undefined);
    page.sessionId = sessionId;
    await page.send('Page.enable');
    await page.send('Runtime.enable');
    return await action(page);
  } finally {
    if (socket) socket.close();
    if (child.pid && child.exitCode === null) {
      if (process.platform === 'win32') spawnSync('taskkill', ['/PID', String(child.pid), '/T', '/F'], { windowsHide: true, stdio: 'ignore' });
      else child.kill('SIGTERM');
    }
    if (!profile.startsWith(directory + path.sep)) throw new Error('Unexpected profile location');
    await fs.rm(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
  }
}

async function measureTurn(page, content, deadlineMs = 130000) {
  return page.evaluate(async ({ content, deadlineMs }) => {
    const input = document.querySelector('#chat-input');
    const form = document.querySelector('[data-chat-form]');
    const messages = document.querySelector('[data-chat-messages]');
    const error = document.querySelector('[data-chat-error]');
    if (!input || input.disabled || form.hidden) throw new Error('Chat is not ready to send');
    input.value = content;
    input.dispatchEvent(new Event('input', { bubbles: true }));
    const initial = messages.querySelectorAll('.chat-message:not(.is-user)').length;
    let started;
    let http;
    let responseBody;
    const controller = new AbortController();
    const originalFetch = window.fetch;
    window.fetch = async (...args) => {
      const begin = performance.now();
      try {
        const [resource, options = {}] = args;
        const signal = options.signal
          ? AbortSignal.any([options.signal, controller.signal]) : controller.signal;
        const response = await originalFetch(resource, { ...options, signal });
        http = { http_status: response.status };
        // Observe the text read by the real frontend; do not await a clone.
        const readText = response.text.bind(response);
        response.text = async () => {
          try {
            const text = await readText();
            if (response.ok) {
              try {
                const body = JSON.parse(text);
                if (typeof body?.assistant_message?.content === 'string') {
                  responseBody = {
                    assistant_message: { content: body.assistant_message.content },
                    user_message: { correction: typeof body.user_message?.correction === 'string'
                      ? body.user_message.correction : null },
                  };
                }
              } catch { /* Invalid JSON is handled by the frontend. */ }
            }
            return text;
          } finally { http.http_ms = performance.now() - begin; }
        };
        return response;
      } catch (failure) {
        http = { http_status: null, http_ms: performance.now() - begin };
        throw failure;
      }
    };
    return new Promise((resolve) => {
      let done = false;
      const finish = async (outcome) => {
        if (done) return;
        done = true;
        observer.disconnect();
        clearTimeout(timer);
        form.removeEventListener('submit', onSubmit, true);
        if (outcome === 'ok') await new Promise((paint) => requestAnimationFrame(() => requestAnimationFrame(paint)));
        const ui_ms = performance.now() - started;
        if (outcome.endsWith('_timeout')) controller.abort();
        window.fetch = originalFetch;
        const last = messages.querySelector('.chat-message:last-child .chat-message-text');
        resolve({ outcome, ui_ms, ...http, body: responseBody,
          rendered_reply: outcome === 'ok' ? last?.textContent : null });
      };
      const observer = new MutationObserver(() => {
        if (messages.querySelectorAll('.chat-message:not(.is-user)').length > initial) finish('ok');
        else if (!error.hidden && error.textContent) finish(http?.http_status ? 'http_error' : 'browser_error');
      });
      observer.observe(document.querySelector('[data-chat-workspace]'), { childList: true, subtree: true, attributes: true });
      const onSubmit = () => { started = performance.now(); };
      form.addEventListener('submit', onSubmit, true);
      const timer = setTimeout(() => finish('browser_timeout'), deadlineMs);
      form.requestSubmit();
    });
  }, { content, deadlineMs });
}

async function runFixtures({ fixtures, base_url }, browser, output, browserRunner = withBrowser) {
  const rows = fixtures.map((fixture) => ({
    id: fixture.id, repetition: fixture.repetition, scenario: fixture.scenario,
    level: fixture.level, content: fixture.content, history: fixture.history,
    expected_correction: fixture.corrected_text, outcome: 'not_started',
  }));
  let runError = null;
  const save = async () => {
    await fs.writeFile(output + '.tmp', JSON.stringify({
      measurement: 'submit event to assistant DOM insertion and two animation frames',
      timeout_scope: 'observed browser deadline; generic HTTP 503 is an error with unknown provider cause',
      run_error: runError, summary: summarizeAttempts(rows), attempts: rows,
    }, null, 2));
    await fs.rename(output + '.tmp', output);
  };
  await fs.mkdir(path.dirname(output), { recursive: true });
  await save();
  try {
    await browserRunner(browser, path.dirname(output), async (page) => {
      for (const [index, fixture] of fixtures.entries()) {
        let observation;
        rows[index].outcome = 'browser_error';
        await save();
        try {
          await page.navigate(base_url + '/chat.html');
          await page.evaluate(({ token, user }) => {
            localStorage.setItem('linguabot-token', token);
            localStorage.setItem('linguabot-user', JSON.stringify(user));
          }, { token: fixture.token, user: fixture.user });
          await page.navigate(base_url + '/chat.html?dialogue=' + fixture.dialogue_id);
          await page.evaluate(async () => {
            for (let attempt = 0; attempt < 600; attempt++) {
              const input = document.querySelector('#chat-input');
              if (input && !input.disabled && !document.querySelector('[data-chat-form]').hidden) return;
              await new Promise((resolve) => setTimeout(resolve, 50));
            }
            throw new Error('Conversation did not become ready');
          });
          observation = await measureTurn(page, fixture.content);
        } catch {
          observation = { outcome: 'browser_error' };
        }
        Object.assign(rows[index], observation);
        await save();
        console.log(fixture.id, fixture.repetition, observation.outcome, Math.round(observation.ui_ms || 0));
      }
    });
  } catch { runError = 'browser_lifecycle_error'; }
  finally { await save(); }
  return { ...summarizeAttempts(rows), run_error: runError };
}

module.exports = { summarizeAttempts, withBrowser, measureTurn, runFixtures };

if (require.main === module) {
  const options = Object.fromEntries(process.argv.slice(2).reduce((pairs, value, index, values) => {
    if (index % 2 === 0) pairs.push([value.replace(/^--/, ''), values[index + 1]]);
    return pairs;
  }, []));
  (async () => {
    const fixtures = JSON.parse(await fs.readFile(options.fixtures, 'utf8'));
    const summary = await runFixtures(fixtures, options.browser, options.output);
    console.log(JSON.stringify(summary));
    if (summary.non_success || summary.run_error) process.exitCode = 1;
  })().catch(() => { console.error('Evaluation runner failed'); process.exitCode = 1; });
}
