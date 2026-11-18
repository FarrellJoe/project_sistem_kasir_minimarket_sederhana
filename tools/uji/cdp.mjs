// cdp.mjs — dependency-free Chrome DevTools Protocol driver for local page testing.
//
//   CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"   # or chromium/google-chrome
//   "$CHROME" --headless=new --remote-debugging-port=9333 \
//     --user-data-dir="$TMPDIR/chrome-prof" --no-first-run --disable-gpu \
//     --window-size=1440,900 about:blank &
//   node cdp.mjs steps.json
//
// steps.json is an array of ops, executed in order:
//   {"op":"inject","source":"window.__errs=[];addEventListener('error',e=>__errs.push(e.message))"}
//   {"op":"goto","url":"http://localhost:8123/kasir.html","settle":400}
//   {"op":"wait","ms":500}
//   {"op":"eval","js":"document.title","label":"judul","timeout":8000}
//   {"op":"shot","path":"C:/tmp/shots/kasir.png"}
//
// Each eval prints `EVAL "label"` then the JSON value, ERROR, or TIMEOUT.
// Exit code stays 0 on page errors: read the printed values.
const port = process.env.CDP_PORT || '9333';

async function targetWs() {
  for (let i = 0; i < 40; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      const page = list.find((t) => t.type === 'page');
      if (page && page.webSocketDebuggerUrl) return page.webSocketDebuggerUrl;
    } catch (e) { /* chrome still booting */ }
    await new Promise((r) => setTimeout(r, 250));
  }
  throw new Error('no page target on port ' + port);
}

const ws = new WebSocket(await targetWs());
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

let seq = 0;
const pending = new Map();
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) {
    pending.get(msg.id).resolve(msg);
    pending.delete(msg.id);
  }
};
function send(method, params = {}) {
  const id = ++seq;
  return new Promise((resolve) => {
    pending.set(id, { resolve });
    ws.send(JSON.stringify({ id, method, params }));
  });
}

async function readyState() {
  const r = await send('Runtime.evaluate', { expression: 'document.readyState', returnByValue: true });
  return r.result?.result?.value;
}

const { readFile, writeFile } = await import('node:fs/promises');
const steps = JSON.parse(await readFile(process.argv[2], 'utf8'));
await send('Page.enable');
await send('Runtime.enable');

for (const step of steps) {
  if (step.op === 'inject') {
    // Persists across navigations: register the error hook once, before any goto.
    await send('Page.addScriptToEvaluateOnNewDocument', { source: step.source });
    console.log('INJECT ok');
  } else if (step.op === 'goto') {
    await send('Page.navigate', { url: step.url });
    for (let i = 0; i < 60; i++) {
      await new Promise((r) => setTimeout(r, 150));
      if ((await readyState()) === 'complete') break;
    }
    await new Promise((r) => setTimeout(r, step.settle ?? 400));
    console.log('GOTO', step.url);
  } else if (step.op === 'wait') {
    await new Promise((r) => setTimeout(r, step.ms));
  } else if (step.op === 'eval') {
    const evalPromise = send('Runtime.evaluate', {
      expression: step.js,
      awaitPromise: true,
      returnByValue: true,
      userGesture: true,
    });
    // A page promise that never settles would hang the whole run: always race it.
    const guard = new Promise((res) => setTimeout(() => res({ timedOut: true }), step.timeout ?? 8000));
    const r = await Promise.race([evalPromise, guard]);
    console.log('EVAL', JSON.stringify(step.label || step.js.slice(0, 70)));
    if (r.timedOut) {
      console.log('  => TIMEOUT');
      continue;
    }
    const err = r.result?.exceptionDetails;
    if (err) console.log('  => ERROR:', JSON.stringify(err.exception?.description || err.text));
    else console.log('  =>', JSON.stringify(r.result?.result?.value));
  } else if (step.op === 'shot') {
    const r = await send('Page.captureScreenshot', { format: 'png' });
    await writeFile(step.path, Buffer.from(r.result.data, 'base64'));
    console.log('SHOT', step.path);
  }
}
ws.close();
