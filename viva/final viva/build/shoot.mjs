// Takes screenshots of the running website and prints HTML files to PDF, using Chrome in headless mode.
// No npm packages: it talks to Chrome over the DevTools protocol with Node's built-in WebSocket.
//
//   node shoot.mjs jobs.json
//
// jobs.json: { "base": "http://localhost:8081/hotel", "jobs": [ ... ] }
//   { "type": "shot", "path": "/rooms", "out": "../screenshots/rooms.png",
//     "width": 1440, "height": 900, "scale": 2, "mobile": false, "fullPage": false,
//     "login": { "email": "...", "password": "..." }, "scrollTo": ".selector", "waitMs": 400 }
//   { "type": "post", "path": "/book", "form": {...}, "login": {...} }       -- performs an action first
//   { "type": "pdf",  "file": "notes.html", "out": "../Notes.pdf" }
//   { "type": "png",  "file": "diagram.html", "out": "../diagrams/x.png", "width": 1600, "height": 900, "selector": "#d" }
import { spawn } from "node:child_process";
import { readFileSync, writeFileSync, mkdtempSync, mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { tmpdir } from "node:os";
import { pathToFileURL } from "node:url";

const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const PORT = 9333;
const config = JSON.parse(readFileSync(process.argv[2], "utf8"));
const here = dirname(resolve(process.argv[2]));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const profile = mkdtempSync(resolve(tmpdir(), "shoot-"));
const chrome = spawn(CHROME, ["--headless=new", `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
  "--no-first-run", "--no-default-browser-check", "--hide-scrollbars", "--force-color-profile=srgb", "about:blank"],
  { stdio: "ignore" });

async function wsUrl() {
  for (let i = 0; i < 50; i++) {
    try { return (await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json()).webSocketDebuggerUrl; }
    catch { await sleep(200); }
  }
  throw new Error("Chrome did not start");
}

let ws, nextId = 1;
const pending = new Map();
const listeners = [];
function send(method, params = {}, sessionId) {
  const id = nextId++;
  ws.send(JSON.stringify({ id, method, params, sessionId }));
  return new Promise((res, rej) => pending.set(id, { res, rej, method }));
}
function waitFor(method, sessionId, timeout = 15000) {
  return new Promise((res) => {
    const l = { method, sessionId, res };
    listeners.push(l);
    setTimeout(() => { const i = listeners.indexOf(l); if (i >= 0) { listeners.splice(i, 1); res(null); } }, timeout);
  });
}

async function login(base, creds) {
  const body = new URLSearchParams({ email: creds.email, password: creds.password });
  const r = await fetch(base + (creds.path || "/login"), { method: "POST", body, redirect: "manual" });
  const cookie = (r.headers.getSetCookie?.() || []).find((c) => c.startsWith("JSESSIONID="));
  if (!cookie) throw new Error("login failed for " + creds.email);
  const id = cookie.split(";")[0].split("=")[1];
  // open the page login redirects to, so its one-time "Welcome back" message is used up
  await fetch(new URL(r.headers.get("location"), base), { headers: { cookie: "JSESSIONID=" + id } });
  return id;
}

async function newPage(width, height, scale, mobile) {
  const { targetId } = await send("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  await send("Page.enable", {}, sessionId);
  await send("Network.enable", {}, sessionId);
  await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: scale, mobile }, sessionId);
  if (mobile) await send("Emulation.setTouchEmulationEnabled", { enabled: true }, sessionId);
  await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "reduce" }] }, sessionId);
  return { targetId, sessionId };
}

async function go(sessionId, url, waitMs = 500) {
  const loaded = waitFor("Page.loadEventFired", sessionId);
  await send("Page.navigate", { url }, sessionId);
  await loaded;
  await send("Runtime.evaluate", { expression: "document.fonts.ready.then(() => true)", awaitPromise: true }, sessionId);
  await sleep(waitMs);
}

async function main() {
  ws = new WebSocket(await wsUrl());
  await new Promise((r) => (ws.onopen = r));
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const p = pending.get(msg.id); pending.delete(msg.id);
      msg.error ? p.rej(new Error(p.method + ": " + msg.error.message)) : p.res(msg.result);
    } else if (msg.method) {
      for (const l of [...listeners]) if (l.method === msg.method && (!l.sessionId || l.sessionId === msg.sessionId)) {
        listeners.splice(listeners.indexOf(l), 1); l.res(msg.params);
      }
    }
  };

  const base = config.base;
  const sessions = {};
  for (const job of config.jobs) {
    const out = job.out ? resolve(here, job.out) : null;
    if (out) mkdirSync(dirname(out), { recursive: true });
    const w = job.width || 1440, h = job.height || 900, scale = job.scale || 2;
    const page = await newPage(w, h, scale, !!job.mobile);
    const s = page.sessionId;
    await send("Network.clearBrowserCookies", {}, s);   // every job starts logged out

    if (job.login) {
      const key = job.login.email;
      sessions[key] = sessions[key] || await login(base, job.login);
      const host = new URL(base);
      await send("Network.setCookie", { name: "JSESSIONID", value: sessions[key], domain: host.hostname, path: host.pathname }, s);
    }

    if (job.type === "shot") {
      await go(s, base + job.path, job.waitMs ?? 600);
      if (job.scrollTo) {
        await send("Runtime.evaluate", { expression: `document.querySelector(${JSON.stringify(job.scrollTo)}).scrollIntoView({block:'start'}); window.scrollBy(0, -${job.offset || 0});` }, s);
        await sleep(300);
      }
      let params = { format: "png" };
      if (job.fullPage) {
        const { result } = await send("Runtime.evaluate", { expression: "document.documentElement.scrollHeight", returnByValue: true }, s);
        params = { format: "png", captureBeyondViewport: true, clip: { x: 0, y: 0, width: w, height: Math.min(result.value, job.maxHeight || 20000), scale: 1 } };
      }
      const { data } = await send("Page.captureScreenshot", params, s);
      writeFileSync(out, Buffer.from(data, "base64"));
      console.log("shot", job.path, "->", job.out);
    } else if (job.type === "png") {
      await go(s, pathToFileURL(resolve(here, job.file)).href, job.waitMs ?? 300);
      let params = { format: "png" };
      if (job.selector) {
        const { result } = await send("Runtime.evaluate", { expression: `JSON.stringify(document.querySelector(${JSON.stringify(job.selector)}).getBoundingClientRect())`, returnByValue: true }, s);
        const r = JSON.parse(result.value);
        params = { format: "png", captureBeyondViewport: true, clip: { x: r.x, y: r.y, width: r.width, height: r.height, scale: 1 } };
      }
      const { data } = await send("Page.captureScreenshot", params, s);
      writeFileSync(out, Buffer.from(data, "base64"));
      console.log("png", job.file, "->", job.out);
    } else if (job.type === "pdf") {
      await go(s, pathToFileURL(resolve(here, job.file)).href, job.waitMs ?? 800);
      const { data } = await send("Page.printToPDF", { printBackground: true, preferCSSPageSize: true, displayHeaderFooter: false }, s);
      writeFileSync(out, Buffer.from(data, "base64"));
      console.log("pdf", job.file, "->", job.out);
    }
    await send("Target.closeTarget", { targetId: page.targetId });
  }
}

main().then(() => { ws.close(); chrome.kill(); process.exit(0); })
      .catch((e) => { console.error(e); chrome.kill(); process.exit(1); });
