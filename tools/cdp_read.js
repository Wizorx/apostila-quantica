// Lê o relatório #__chk de uma página aberta num Edge/Chrome com --remote-debugging-port.
// Uso: node cdp_read.js PORT [expressão JS] [timeout_s]
const port = process.argv[2];
const expr = process.argv[3] || "(document.getElementById('__chk')||{}).textContent || ''";
const timeout = (parseInt(process.argv[4] || "90", 10)) * 1000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const t0 = Date.now();
  let target = null;
  while (Date.now() - t0 < timeout) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      target = list.find((t) => t.type === "page" && t.url.startsWith("file:"));
      if (target) break;
    } catch (e) {}
    await sleep(300);
  }
  if (!target) { console.error("sem página"); process.exit(2); }
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let id = 0; const pend = {};
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend[d.id]) { pend[d.id](d); delete pend[d.id]; } };
  const call = (method, params) => new Promise((res) => { const i = ++id; pend[i] = res; ws.send(JSON.stringify({ id: i, method, params })); });
  while (Date.now() - t0 < timeout) {
    const r = await call("Runtime.evaluate", { expression: expr, returnByValue: true });
    const v = r.result && r.result.result && r.result.result.value;
    if (v) { console.log(typeof v === "string" ? v : JSON.stringify(v)); ws.close(); process.exit(0); }
    await sleep(500);
  }
  console.error("tempo esgotado"); process.exit(3);
})();
