// Ask the ontology agent the questions of ask_server.py. This is the body of an async function: run it inside one browser tab, with a tool that can pass the Playwright page as `tab` and a function that waits as `sleep(ms)`. One call asks for about two minutes.
// Before use: B = the address that ask_server.py prints. O = the address of the ontology. W = a different wait for each tab (0, 2000, 4000 ...), so that two tabs never get the same question.
// Every question starts with a reload of the page, so it is a new conversation. The answer is finished when the button "Copy text" appears.
// If the call returns "pending", the answer was not finished in time: call again in the same tab with that value instead of null in "let v = null", and it is collected.
const W = 0, B = 'http://127.0.0.1:8941/<key>/', O = 'https://app.fabric.microsoft.com/groups/<workspace>/ontologies/<ontology>?experience=fabric-developer';
const t0 = Date.now(), el = () => Date.now() - t0, log = [], no = t => { throw Error(t) }, X = s => tab.locator('#' + s).textContent();
const F = tab.frameLocator('iframe[src*="pbiont"][src*="iframeType=page"]'), x = F.getByRole('textbox', { name: 'Say something' }), a = F.getByText('Ontology agent', { exact: true }).first();
const m = F.locator('.fai-CopilotMessage__content').last(), c = m.locator('.fai-ChainOfThought').first();
const T = async (f, n = 8) => { for (;;) try { return await f() } catch (e) { if (!--n) throw e; await sleep(900) } };
const U = async (l, s) => { for (const z = Date.now(); Date.now() - z < s && el() < 165000 - W / 2; await sleep(1000)) if (await l.count()) return 1; return 0 };
await sleep(W); let v = null;
while (v || el() < 113000 - W) {
  if (!v) { await tab.goto(B + 'next'); const id = (await X('id')).trim(); if (!id) break; v = { label: await X('label'), id, run: +await X('run'), question: await X('q'), answer: '', steps: '' } }
  try {
    if (!v.sent) {
      await tab.goto(O); await tab.waitForURL('**/entity/**', { timeout: 40000 }).catch(() => {}); await U(a, 40000);
      // the panel of the agent is sometimes closed, and the text box sometimes loses the first text: look, and do it again
      await T(async () => { if (!await x.count()) { await a.click(); await U(x, 8000) || no('closed') } }); await sleep(400);
      await T(async () => { await x.click(); await x.fill(v.question); (await x.textContent()).trim() === v.question.trim() || no('not filled') }); v.sent = Date.now(); await x.press('Enter')
    }
    if (!await U(F.getByRole('button', { name: 'Copy text' }).first(), 160000)) return { log, pending: v };
    v.seconds = Math.round((Date.now() - v.sent) / 100) / 10;
    await T(async () => { const h = await c.count() ? await c.innerText() : '', f = await m.innerText(); f.startsWith(h) || no('moving'); v.steps = h; (v.answer = f.slice(h.length).trim()) || no('no answer yet') });
    // "Reasoning" closes itself after the answer: open it to read the queries
    if (await c.count() && v.steps.length < 40) await T(async () => { await c.getByRole('button', { name: 'Reasoning' }).first().click(); await sleep(400); v.steps = await c.innerText(); v.steps.length < 40 && no('closed') }, 4);
    v.steps = v.steps.replace(/^\s*Reasoning\s*/, '').slice(0, 30000)
  } catch (e) { v.error = String(e).slice(0, 200) }
  await tab.goto(B + 'form'); await tab.locator('#t').fill(JSON.stringify(v)); await tab.locator('#s').click(); await U(tab.locator('#ok'), 8000); log.push([v.id, v.run, v.seconds, v.answer.length, v.error || ''].join(' ')); v = null
}
return { log, ms: el() }
