// SPDX-License-Identifier: MIT
// End-to-end check of the web host in a real browser: it serves the packed demo (build.sh), opens it in a headless
// Chrome of its own, and types, clicks and scrolls as the page's own events. What the app then has is read from the
// elements the page keeps for a screen reader. Each burst is sent by one script, so its events reach the app within
// one frame.
//
// Usage: node test_page.mjs [DIR]      needs Node 22 and Chrome ($CHROME, or where it is usually installed)
//   DIR  the packed page (out/pack/web); the page is saved beside it as failed.png when a check fails
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { setTimeout as sleep } from 'node:timers/promises';

const dir = process.argv[2] || join(dirname(fileURLToPath(import.meta.url)), 'out/pack/web');
const chrome = [process.env.CHROME, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome',
  '/usr/bin/chromium'].find((path) => path && existsSync(path));
if (!chrome) { console.error('test_page: no Chrome found; set CHROME'); process.exit(2); }

const profile = mkdtempSync(join(tmpdir(), 'ceeui-web-test-'));
const port = 20000 + Math.floor(Math.random() * 20000);
const server = spawn('python3', ['serve.py', String(port)], { cwd: dir, stdio: 'ignore' });
const browser = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run',
  '--no-default-browser-check', '--window-size=1024,700', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });

function stop() {
  server.kill();
  browser.kill();
}

/** Until `ask` answers something true, for at most `seconds`; its answer. */
async function until(what, ask, seconds = 10) {
  const end = Date.now() + seconds * 1000;
  let answer;
  while (Date.now() < end) {
    answer = await ask();
    if (answer) return answer;
    await sleep(50);
  }
  throw new Error(`${what}: not within ${seconds} s`);
}

async function connect() {
  const address = await new Promise((resolve, reject) => {
    let said = '';
    browser.stderr.on('data', (data) => {
      said += data;
      const found = said.match(/DevTools listening on (ws:\S+)/);
      if (found) resolve(found[1]);
    });
    browser.on('exit', () => reject(new Error('Chrome quit: ' + said.slice(-500))));
    setTimeout(() => reject(new Error('Chrome did not start: ' + said.slice(-500))), 30000).unref();
  });
  const host = new URL(address).host;
  const page = await until('a page', async () => (await (await fetch(`http://${host}/json/list`)).json()).find((t) => t.type === 'page'));
  const socket = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = () => reject(new Error('no DevTools connection')); });
  const asked = new Map();   // the calls Chrome has not answered yet, by id
  let last = 0;
  socket.onmessage = (message) => {
    const said = JSON.parse(message.data);
    const ask = asked.get(said.id);
    if (ask === undefined) return;   // an event, or an answer that came too late
    asked.delete(said.id);
    clearTimeout(ask.late);
    if (said.error) ask.reject(new Error(`${ask.method}: ${said.error.message}`));
    else ask.resolve(said.result);
  };
  browser.on('exit', (code) => {
    for (const ask of asked.values()) ask.reject(new Error(`${ask.method}: Chrome quit, code ${code}`));
  });
  const call = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++last;
    const late = setTimeout(() => { asked.delete(id); reject(new Error(`${method}: no answer from Chrome in 15 s`)); }, 15000);
    asked.set(id, { method, resolve, reject, late });
    socket.send(JSON.stringify({ id, method, params }));
  });
  const run = async (script) => {
    const { result, exceptionDetails } = await call('Runtime.evaluate', { expression: script, returnByValue: true, awaitPromise: true });
    if (exceptionDetails) throw new Error(exceptionDetails.exception?.description || exceptionDetails.text);
    return result.value;
  };
  return { call, run };
}

// What the bursts use, put in the page.
const HELPERS = `
  window.t = {
    canvas: document.getElementById('frame'),
    access: document.getElementById('access'),
    named(name) { return [...this.access.querySelectorAll('[aria-label]')].find((e) => e.getAttribute('aria-label') === name); },
    row() { return this.access.querySelector('[role=option], [role=row]'); },
    fields() { return [...this.access.querySelectorAll('input')]; },
    // What the page's list "Live state" says of name: the text at the right end of its line.
    state(name) {
      const text = (e) => e.getAttribute('aria-label') || e.textContent;
      const all = [...this.access.querySelectorAll('*')].filter((e) => e.childElementCount === 0);
      const y = all.find((e) => text(e) === name).getBoundingClientRect().y;
      return text(all.filter((e) => Math.abs(e.getBoundingClientRect().y - y) < 3).pop());
    },
    values() { return this.fields().map((e) => e.value); },
    middle(e) { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; },
    pointer(type, [x, y], ctrlKey = false) {
      this.canvas.dispatchEvent(new PointerEvent(type, { clientX: x, clientY: y, pointerId: 1, pointerType: 'mouse', isPrimary: true, button: 0, ctrlKey, bubbles: true }));
    },
    finger: 100,
    tap(at) {
      const what = { clientX: at[0], clientY: at[1], pointerId: ++this.finger, pointerType: 'touch', isPrimary: true, button: 0, bubbles: true };
      for (const type of ['pointerdown', 'pointerup']) this.canvas.dispatchEvent(new PointerEvent(type, what));
    },
    click(at) { for (const type of ['pointermove', 'pointerdown', 'pointerup']) this.pointer(type, at); },
    wheel(dy) { this.canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: dy, bubbles: true, cancelable: true })); },
    // '<' is Backspace, '>' Tab, '^' Home, '[' Left, '!' Enter; the rest letters.
    type(script) {
      const keys = { '<': 'Backspace', '>': 'Tab', '^': 'Home', '[': 'ArrowLeft', '!': 'Enter' };
      for (const c of script) {
        const what = keys[c] ? { code: keys[c], key: keys[c] } : { code: 'Key' + c.toUpperCase(), key: c };
        const to = this.access.contains(document.activeElement) ? document.activeElement : this.access;
        for (const type of ['keydown', 'keyup']) to.dispatchEvent(new KeyboardEvent(type, { ...what, bubbles: true, cancelable: true }));
      }
    },
  };`;

let page;

/** Runs `script` in the page; what `ask` answers must come to `wanted` and stay so. */
async function check(what, script, ask, wanted) {
  const goal = JSON.stringify(wanted);
  await page.run(script);
  let answer;
  const end = Date.now() + 5000;
  do {
    await sleep(50);
    answer = JSON.stringify(await page.run(ask));
  } while (answer !== goal && Date.now() < end);
  await sleep(150);
  answer = JSON.stringify(await page.run(ask));
  if (answer !== goal) throw new Error(`${what}: ${answer}, not ${goal}`);
  console.log(`ok: ${what}`);
}

/** Opens the demo, and waits until it has drawn. */
async function open() {
  await page.call('Page.navigate', { url: `http://127.0.0.1:${port}/` });
  await until('the page', () => page.run(`document.getElementById('access') !== null`));
  await page.run(HELPERS);
  await until('the demo', () => page.run(`t.named('Controls') !== undefined`), 30);
}

try {
  page = await connect();
  await until('the server', () => fetch(`http://127.0.0.1:${port}/`).then((r) => r.ok, () => false));
  await page.call('Page.enable');
  await open();

  // A click, and the mouse gone from there within the same frame: it opens what it was on.
  await check('a click, then the mouse moved away', `t.click(t.middle(t.named('Controls'))); t.pointer('pointermove', [600, 600]);`,
    `t.fields().length`, 2);

  // Keys and letters typed at once keep their order.
  const typing = [['teh<<he', 'the', ''], ['ab>cd', 'ab', 'cd'], ['abc^x', 'xabc', ''], ['ab[c', 'acb', ''], ['ab!c', 'ab', ''],
    ['abc<<<', '', '']];
  for (const [script, name, note] of typing) {
    await page.run(`t.click(t.middle(t.named('Clear')))`);
    await until('the fields cleared', () => page.run(`t.values().join('') === ''`));
    await page.run(`t.click(t.middle(t.fields()[0]))`);
    await until('the field focused', () => page.run(`document.activeElement === t.fields()[0]`));
    await check(`typed at once: ${script}`, `t.type(${JSON.stringify(script)})`, `t.values()`, [name, note]);
  }

  // The same with a finger: a tap goes between the letters before it and those after it.
  await page.run(`t.click(t.middle(t.named('Clear')))`);
  await until('the fields cleared', () => page.run(`t.values().join('') === ''`));
  await page.run(`t.click(t.middle(t.fields()[0]))`);
  await until('the field focused', () => page.run(`document.activeElement === t.fields()[0]`));
  await check('letters, a tap on the other field, letters', `t.type('ab'); t.tap(t.middle(t.fields()[1])); t.type('cd')`,
    `t.values()`, ['ab', 'cd']);

  // A tap is one click, whatever came just before it (up to 0.2.3 it could be two), and two taps are two.
  let saves = 0;
  for (const [what, script, taps] of [['a tap', '', 1], ['letters, then a tap', `t.type('ab');`, 1], ['two taps', `t.tap(t.middle(t.named('Save')));`, 2]]) {
    for (let n = 0; n < 5; n++) {
      saves += taps;
      await check(`${what}: ${taps} more`, `${script} t.tap(t.middle(t.named('Save')))`, `t.state('saves')`, String(saves));
    }
  }

  // The wheel turned over a list, and the mouse gone from there within the same frame: the list scrolls.
  await page.run(`t.click(t.middle(t.named('Lists')))`);
  const top = await until('the list', () => page.run(`t.row()?.getBoundingClientRect().y`));
  await page.run(`{ const at = t.middle(t.row()); t.pointer('pointermove', at); t.wheel(120); t.pointer('pointermove', [100, 600]); }`);
  await until('a wheel turn, then the mouse moved away: the list scrolled', async () =>
    (await page.run(`t.row()?.getBoundingClientRect().y ?? -1000`)) < top - 10, 5);
  console.log('ok: a wheel turn, then the mouse moved away');

  // Control and a click is a click, but on an Apple system a right click, also when Control is let go before the button:
  // the demo's menu opens, and what is under the mouse is not pressed.
  const controlClick = `{ const at = t.middle(t.named('Controls')); t.pointer('pointermove', at);
    t.pointer('pointerdown', at, true); t.pointer('pointerup', at); }`;
  const shown = `[t.named('Cut') !== undefined, t.fields().length]`;
  await page.call('Page.addScriptToEvaluateOnNewDocument', { source: `Object.defineProperty(navigator, 'platform', { get: () => window.system })` });
  for (const [system, wanted] of [['Linux x86_64', [false, 2]], ['MacIntel', [true, 0]]]) {
    await page.call('Page.addScriptToEvaluateOnNewDocument', { source: `window.system = '${system}'` });
    await open();
    await check(`Control and a click on ${system}`, controlClick, shown, wanted);
  }
  console.log('ok');
} catch (error) {
  console.error('test_page: ' + error.message);
  const picture = await page?.call('Page.captureScreenshot').catch(() => null);
  if (picture) writeFileSync(join(dir, '..', 'failed.png'), Buffer.from(picture.data, 'base64'));
  process.exitCode = 1;
} finally {
  // Chrome writes to its profile until it has quit, which takes a slow machine more than a moment.
  const quit = new Promise((resolve) => browser.once('exit', resolve));
  const running = browser.exitCode === null && browser.signalCode === null;
  stop();
  if (running && await Promise.race([quit.then(() => false), sleep(10000).then(() => true)])) {
    browser.kill('SIGKILL');
    await quit;
  }
  // Its other processes may outlive it for a moment and write one more file, which rmSync's own retries do not look for.
  // What is left in the temporary folder after that says nothing of the page.
  for (let left = 10; left > 0; left -= 1) {
    try {
      rmSync(profile, { recursive: true, force: true });
      break;
    } catch (error) {
      if (left === 1) console.error('test_page: left ' + profile + ': ' + error.message);
      await sleep(200);
    }
  }
}
process.exit();
