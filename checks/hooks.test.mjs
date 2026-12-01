// Behaviour tests for the omp hook and the OpenCode plugin, run under Bun with
// the host APIs stubbed: no account, model, or running agent needed.
//   bun checks/hooks.test.mjs
// They cover the background run, the timeout (process group, SIGTERM then
// SIGKILL), crash-versus-timeout reporting, one run in flight with one queued
// rerun, per-instance state, and behaviour without a UI.
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const repo = join(dirname(fileURLToPath(import.meta.url)), "..");
const out = mkdtempSync(join(tmpdir(), "refract-hooks-"));
process.on("exit", () => rmSync(out, { recursive: true, force: true }));
import { readFileSync, writeFileSync, existsSync } from "node:fs";
const block = (file) => readFileSync(`${repo}/platforms/${file}`, "utf8");
const sleep = ms => new Promise(r => setTimeout(r, ms));
const alive = pid => { try { process.kill(pid, 0); return true } catch { return false } };
let n = 0, fails = 0;
const ok = (name, cond, extra = "") => { console.log(`${cond ? "PASS" : "FAIL"}  ${name} ${extra}`); if (!cond) fails++; };
const make = (src, ext, cmd, sub = {}) => {
  const f = `${out}/h${++n}.${ext}`;
  let s = src.replace('{{TEST_COMMAND_JSON}}', JSON.stringify(cmd));
  for (const [a, b] of Object.entries(sub)) { if (!s.includes(a)) throw new Error("missing " + a); s = s.replaceAll(a, b); }
  writeFileSync(f, s); return f;
};
const counter = (tail = "") => { const f = `${out}/count${n + 1}`; return { cmd: `echo x >> '${f}'; sleep 0.4${tail}`, runs: () => existsSync(f) ? readFileSync(f, "utf8").trim().split("\n").length : 0 }; };

// ---------- OpenCode
const oc = block("opencode/refract-check.js");
const fast = { "120_000": "400", "5_000": "300" };
const ocHost = async (cmd, sub = {}) => {
  const toasts = []; const mod = await import(make(oc, "js", cmd, sub));
  const h = await mod.RefractCheck({ client: { tui: { showToast: async ({ body }) => { toasts.push(body); return true; } } }, directory: out });
  return { toasts, h, idle: () => h.event({ event: { type: "session.idle" } }) };
};
{ const h = await ocHost(`exit 3`); await h.idle(); await sleep(300); ok("oc: failing -> 'failed' toast", h.toasts.length === 1 && /failed/.test(h.toasts[0].message)); }
{ const h = await ocHost(`true`); await h.idle(); await h.h.event({ event: { type: "session.updated" } }); await sleep(300); ok("oc: passing -> no toast", h.toasts.length === 0); }
{ const h = await ocHost(`true; kill -SEGV $$`); await h.idle(); await sleep(300); ok("oc: crash by signal -> 'failed', not 'timed out'", h.toasts.length === 1 && /failed/.test(h.toasts[0].message), JSON.stringify(h.toasts)); }
{ const pidf = `${out}/gc.pid`; const h = await ocHost(`trap '' TERM; sleep 30 & echo $! > '${pidf}'; wait`, fast);
  const t = Date.now(); await h.idle(); const dt = Date.now() - t; await sleep(200); const gc = +readFileSync(pidf, "utf8");
  ok("oc: handler returns at once", dt < 50, `(${dt}ms)`); ok("oc: grandchild running before timeout", alive(gc));
  await sleep(1000);
  ok("oc: TERM-ignoring grandchild killed after grace", !alive(gc));
  ok("oc: one 'timed out' toast", h.toasts.length === 1 && /timed out/.test(h.toasts[0].message), JSON.stringify(h.toasts));
  rmSync(pidf); await h.idle(); await sleep(200); ok("oc: guard released after timeout (a new run starts)", existsSync(pidf)); }
{ const c = counter(); const h = await ocHost(c.cmd); await h.idle(); await sleep(100); await h.idle(); await h.idle(); await sleep(1500);
  ok("oc: 3 idles during a run -> exactly 2 runs", c.runs() === 2, `(runs=${c.runs()})`); }
{ const c = counter("; exit 1"); const h = await ocHost(c.cmd); const iv = setInterval(() => h.idle(), 150); await sleep(1500); clearInterval(iv);
  ok("oc: failures reported while session stays busy", h.toasts.length >= 2, `(toasts=${h.toasts.length}, runs=${c.runs()})`); await sleep(1000); }
{ // One imported module, two instances, as OpenCode loads it: a shared guard would queue b's run behind a's.
  const c = counter(); const mod = await import(make(oc, "js", c.cmd)); const client = { tui: { showToast: async () => true } };
  const a = await mod.RefractCheck({ client, directory: out }); const b = await mod.RefractCheck({ client, directory: out });
  await a.event({ event: { type: "session.idle" } }); await sleep(50); await b.event({ event: { type: "session.idle" } }); await sleep(200);
  ok("oc: two instances of one module run independently", c.runs() === 2, `(runs after 250ms=${c.runs()})`); await sleep(500); }
{ const mod = await import(make(oc, "js", "false")); let threw = false; process.once("unhandledRejection", () => { threw = true; });
  const h = await mod.RefractCheck({ client: { tui: { showToast: async () => { throw new Error("no tui"); } } }, directory: out });
  await h.event({ event: { type: "session.idle" } }); await sleep(300); ok("oc: toast failure is swallowed", !threw); }
{ const h = await ocHost(`a="quote's \\"x\\""; false || exit 7`); await h.idle(); await sleep(300); ok("oc: quotes and operators", h.toasts.length === 1 && /failed/.test(h.toasts[0].message)); }

// ---------- omp
const omp = block("omp/refract-check.ts");
const ompHost = async (cmd, hasUI = true) => {
  const notes = []; let handler, execs = 0;
  const pi = { on: (ev, fn) => { if (ev === "agent_end") handler = fn; },
    exec: async (bin, args, o) => { execs++; const p = Bun.spawn([bin, ...args], { cwd: o.cwd, timeout: o.timeout, stdout: "ignore", stderr: "ignore" }); const code = await p.exited; return { code, killed: p.signalCode === "SIGTERM" && o.timeout < 1000 }; } };
  const mod = await import(make(omp, "ts", cmd, { "120_000": "300" })); mod.default(pi);
  const ctx = { cwd: out, hasUI, ui: { notify: (m, level) => notes.push({ m, level }) } };
  return { notes, end: () => handler({}, ctx), execs: () => execs };
};
{ const h = await ompHost(`exit 2`); const r = h.end(); await sleep(300);
  ok("omp: handler synchronous", r === undefined); ok("omp: failing -> one 'failed' warning", h.notes.length === 1 && /failed/.test(h.notes[0].m)); }
{ const h = await ompHost(`true`); h.end(); await sleep(300); ok("omp: passing -> no warning", h.notes.length === 0); }
{ const h = await ompHost(`sleep 5`); h.end(); await sleep(800); ok("omp: timeout -> 'timed out'", h.notes.length === 1 && /timed out/.test(h.notes[0].m), JSON.stringify(h.notes)); }
{ const c = counter(); const h = await ompHost(c.cmd); h.end(); await sleep(100); h.end(); h.end(); await sleep(1500); ok("omp: 3 turn ends during a run -> 2 runs", c.runs() === 2, `(runs=${c.runs()})`);
  h.end(); await sleep(700); ok("omp: guard released", c.runs() === 3); }
{ const c = counter("; exit 1"); const h = await ompHost(c.cmd); h.end(); await sleep(100); h.end(); await sleep(1500); ok("omp: every failed run reported", h.notes.length === 2, `(notes=${h.notes.length})`); }
{ const h = await ompHost(`exit 1`, false); h.end(); await sleep(300); ok("omp: no UI -> nothing runs", h.execs() === 0 && h.notes.length === 0); }
{ const notes = []; let handler; const pi = { on: (e, f) => { handler = f; }, exec: async () => { throw new Error("boom"); } };
  const mod = await import(make(omp, "ts", "true")); mod.default(pi); const ctx = { cwd: out, hasUI: true, ui: { notify: m => notes.push(m) } };
  handler({}, ctx); await sleep(50); handler({}, ctx); await sleep(100); ok("omp: exec error reported, guard released", notes.length === 2 && /could not run/.test(notes[0]), `(notes=${notes.length})`); }
console.log(fails ? `\n${fails} FAILED` : "\nall passed"); process.exit(fails ? 1 : 0);
