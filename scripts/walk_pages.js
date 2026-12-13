/* Walk the built pages in a headless browser and fail when a script error or a dead end turns up.

   Usage, from the repository root, after the three build commands:
     npm install --no-save playwright
     node scripts/walk_pages.js

   CHROME_PATH uses a browser that is already installed, and CHROME_ARGS passes it options, for example
   CHROME_ARGS=--no-sandbox in a container.

   What it does:
   - Full architecture: follows every tour of every industry reading to its summary, in the default view and in
     the self-managed view. On one step that depends on local rules it expects the pointer to the location picker,
     then a rule with an official link for the UAE and for the EU. With detailed lines on, it steps through the banking tours, opens every tab of every
     step card and one connection per step, and expects the card to list the connections the diagram lights.
   - Whiteboard: opens the decision guide of every decision point. Picks every use case of every industry reading above
     the board and walks it to its last step: the list has to be the one the full architecture shows, and every step
     has to light a part and name itself in the link. Starts the flow sheet from the consumers of decision 1, then
     resets the session both ways and takes one reset back.
   - Version: every page shows the same one in the top bar and the footer. A reader who last saw an older version gets a
     mark on the number, and What changed marks the versions that are new for that reader.
   - Designer: loads the full reference architecture and reads the review, which must have nothing to fix.
   - Facts and sources: follows every Source link on the full architecture and expects it to show its claims.
   The pages make no network request that they need, so the run works offline; the fonts are the only thing missing. */
const path = require('path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '..');
const url = (page, query) => 'file://' + path.join(root, page) + (query || '');
const problems = [];
const wait = (page, ms) => page.waitForTimeout(ms);

async function tours(page, run) {
  await page.goto(url('index.html', run ? '?run=' + run : ''), { waitUntil: 'domcontentloaded' });
  await wait(page, 800);
  await page.click('#vsum');
  const readings = await page.$$eval('#inds .ib', els => els.length);
  let walked = 0;
  for (let i = 0; i < readings; i++) {
    await page.click(`#inds .ib[data-i="${i}"]`);
    await wait(page, 120);
    const reading = await page.$eval(`#inds .ib[data-i="${i}"]`, e => e.textContent.trim());
    const chips = await page.$$eval('#chips .chip', els => els.filter(e => !e.hidden).length);
    for (let k = 0; k < chips - 1; k++) {
      await page.click(`#chips .chip[data-u="${k}"]`);
      await wait(page, 200);
      const name = await page.$eval('#tname', e => e.textContent.trim()).catch(() => '');
      const seen = [];
      for (let s = 0; s < 20; s++) {
        const label = await page.$eval('#tstep', e => e.textContent.trim()).catch(() => '');
        const title = await page.$eval('#tcard h3', e => e.textContent.trim()).catch(() => '');
        if (seen.length && seen[seen.length - 1] === label + '|' + title) break;
        if (!title) problems.push(`${reading}, ${name}: the card at "${label}" has no title.`);
        seen.push(label + '|' + title);
        await page.focus('#cv');
        await page.keyboard.press('ArrowRight');
        await wait(page, 140);
      }
      if (!seen.length || !/^Summary/.test(seen[seen.length - 1])) problems.push(`${reading}, ${name} (${run || 'default'} view): the tour did not reach its summary.`);
      walked++;
      await page.keyboard.press('Escape');
      await wait(page, 100);
    }
  }
  return walked;
}

async function guides(page) {
  await page.goto(url('whiteboarding.html'), { waitUntil: 'domcontentloaded' });
  await wait(page, 900);
  const steps = await page.evaluate(() => JSON.parse(document.getElementById('wbdata').textContent).steps.map(s => s.mode));
  let opened = 0;
  const modes = [...new Set(steps)];
  for (let part = 0; part < modes.length; part++) {
    // the decision points fill the first parts of the board, in order: one tab per mode
    await page.click(`.partrow .tab[data-m="${part}"]`);
    await wait(page, 300);
    for (let s = 0; s < steps.filter(m => m === modes[part]).length; s++) {
      const button = await page.$('#card button:has-text("Open the decision guide")');
      if (button) {
        await button.click();
        await wait(page, 300);
        if (await page.$eval('#dlg', d => d.open && d.innerText.length > 200)) opened++;
        await page.keyboard.press('Escape');
        await wait(page, 150);
      }
      await page.focus('#cv');
      await page.keyboard.press('ArrowRight');
      await wait(page, 250);
    }
  }
  if (opened !== steps.length) problems.push(`Whiteboard: ${opened} of ${steps.length} decision guides opened.`);
  return opened;
}

async function reference(page) {
  await page.goto(url('designer.html'), { waitUntil: 'domcontentloaded' });
  await wait(page, 800);
  await page.evaluate(() => { try { localStorage.clear(); } catch (e) { /* no storage on file pages in some browsers */ } });
  await page.reload({ waitUntil: 'domcontentloaded' });
  await wait(page, 800);
  await page.click('#dztpl');
  await wait(page, 300);
  await page.click('#dztplmenu button:has-text("Full reference")');
  await wait(page, 1800);
  if (await page.$eval('#dzdlg', d => d.open)) {
    const ok = await page.$('#dzdlg button.pri');
    if (ok) await ok.click();
    await wait(page, 1200);
  }
  const parts = await page.$$eval('#nL > g', els => els.length);
  await page.click('#tab-review');
  await wait(page, 500);
  const review = await page.$eval('#pan-review', e => e.innerText);
  const fix = (review.match(/(\d+) to fix/) || [])[1];
  if (fix !== '0') problems.push(`Designer: the full reference has ${fix === undefined ? 'no review count' : fix + ' to fix'} in its own review.`);
  if (/is not connected|are not connected/.test(review)) problems.push('Designer: the full reference has parts that are not connected.');
  return parts;
}

async function sources(page) {
  await page.goto(url('index.html'), { waitUntil: 'domcontentloaded' });
  await wait(page, 600);
  const links = await page.evaluate(() => {
    const out = new Set([...document.querySelectorAll('a.srcl')].map(a => a.getAttribute('href')));
    const data = JSON.parse(document.getElementById('dgdata').textContent);
    const tours = [...data.ucs];
    for (const ind of data.inds) for (const tour of ind.tours || []) tours.push(tour);
    for (const tour of tours) for (const step of tour.steps) if (step.f) out.add(data.srcpage + (step.f.length > 1 ? '#f=' + step.f.join(',') : '#fact-' + step.f[0]));
    return [...out];
  });
  if (!links.length) problems.push('Full architecture: no Source links were found.');
  for (const href of links) {
    await page.goto(url(href.split('#')[0], '#' + href.split('#')[1]), { waitUntil: 'domcontentloaded' });
    await wait(page, 250);
    const want = href.includes('#f=') ? href.split('#f=')[1].split(',').length : 1;
    const got = await page.evaluate(h => h.startsWith('f=')
      ? document.querySelectorAll('details.fact:not([hidden])[open]').length
      : (document.getElementById(h) && document.getElementById(h).open ? 1 : 0), href.split('#')[1]);
    if (got !== want) problems.push(`Facts and sources: ${href} shows ${got} claim${got === 1 ? '' : 's'}, not ${want}.`);
  }
  await page.goto(url('sources.html'), { waitUntil: 'domcontentloaded' });
  await wait(page, 400);
  const all = await page.$$eval('details.fact', els => els.length);
  const first = await page.$eval('#fp option:nth-child(2)', o => o.value);
  await page.selectOption('#fp', first);
  await wait(page, 150);
  const some = await page.$$eval('details.fact:not([hidden])', els => els.length);
  if (!(some > 0 && some < all)) problems.push(`Facts and sources: the product filter shows ${some} of ${all} claims.`);
  return links.length;
}

// Country rules: every country shows cards in every reading, the marks follow the switch, and the choice survives a reload.
async function countriesWalk(page) {
  let n = 0;
  await page.goto(url('index.html'));
  await wait(page, 400);
  const codes = await page.$$eval('#ctry option', os => os.map(o => o.value).filter(v => v !== 'global'));
  if ((await page.$$eval('#regs .reg', els => els.length)) !== 0) problems.push('Country rules: Global should show no cards.');
  if (!(await page.$eval('#resb', b => b.disabled))) problems.push('Country rules: the residency switch should be off limits until a country is picked.');
  for (const c of codes) {
    await page.selectOption('#ctry', c);
    const inds = await page.$$eval('.ib', bs => bs.length);
    for (let i = 0; i < inds; i++) {
      await page.evaluate(k => document.querySelectorAll('.ib')[k].click(), i);
      await wait(page, 60);
      const cards = await page.$$eval('#regs .reg', els => els.length);
      if (!cards) problems.push(`Country rules: ${c} shows no card in reading ${i}.`);
      n += cards;
    }
  }
  await page.evaluate(() => document.querySelectorAll('.ib')[0].click());
  await page.selectOption('#ctry', 'sa');
  await page.click('#resb');
  await wait(page, 150);
  if (!(await page.$$eval('svg .resm', els => els.length))) problems.push('Residency marks: none drawn for Saudi Arabia.');
  await page.reload();
  await wait(page, 400);
  if ((await page.$eval('#ctry', s => s.value)) !== 'sa' || !(await page.$$eval('svg .resm', els => els.length))) problems.push('Country rules: the choice did not survive a reload.');
  for (const other of ['whiteboarding.html', 'designer.html']) {
    await page.goto(url(other));
    await wait(page, 500);
    if ((await page.$eval('#ctry', s => s.value)) !== 'sa') problems.push(`${other}: the country chosen on another page is not kept.`);
    if (!(await page.$('#reskey details.crules'))) problems.push(`${other}: the list of rules is missing.`);
  }
  await page.click('#resb');
  await page.selectOption('#ctry', 'global');
  await wait(page, 100);
  if (await page.$$eval('svg .resm', els => els.length)) problems.push('Residency marks: still drawn after returning to Global.');
  return n;
}

// Neutral tours: a step that depends on local rules points to the selector, then lists the chosen place's rules with official links.
async function rulesPointer(page) {
  await page.goto(url('index.html', '?ind=banking#trace-bankcredit-5'), { waitUntil: 'domcontentloaded' });
  await wait(page, 700);
  if (!(await page.$('#tcard .rl [data-act=pickc]'))) problems.push('Neutral tours: with no location picked, the step does not point to the location picker.');
  let seen = 0;
  for (const c of ['ae', 'eu']) {
    await page.selectOption('#ctry', c);
    await wait(page, 200);
    if (!(await page.$('#tcard .rl [data-act=steprules]'))) { problems.push(`Neutral tours: ${c} lists no rule for the step.`); continue; }
    await page.click('#tcard .rl [data-act=steprules]');
    await wait(page, 80);
    const row = await page.$('#tcard .tdetail .crow[data-rule]');
    if (row) { await row.click(); await wait(page, 80); }
    const href = await page.$eval('#tcard .tdetail a[href]', a => a.getAttribute('href')).catch(() => '');
    if (!/^https:\/\//.test(href)) problems.push(`Neutral tours: the rule opened for ${c} has no source link.`);
    else seen++;
    await page.click('#tcard [data-act=hidedetail]');
  }
  await page.selectOption('#ctry', 'global');
  await page.keyboard.press('Escape');
  return seen;
}

// Detailed lines: one reading, every step. The step card has its four tabs, lists the lit connections, and one opens and closes.
// every use case of every reading, picked above the board and walked to its last step: the same list as the full architecture
async function walks(page) {
  await page.goto(url('index.html'), { waitUntil: 'domcontentloaded' });
  const arch = await page.evaluate(() => { const D = JSON.parse(document.getElementById('dgdata').textContent); return D.inds.map(I => (I.tours || D.ucs).map(u => [u.id, u.name, u.steps.length])); });
  await page.goto(url('whiteboarding.html'), { waitUntil: 'domcontentloaded' });
  await wait(page, 800);
  await page.click('#vsum');
  let walked = 0;
  for (let i = 0; i < arch.length; i++) {
    await page.click(`#pick .ib[data-i="${i}"]`);
    await wait(page, 150);
    const reading = await page.$eval(`#pick .ib[data-i="${i}"]`, e => e.textContent.trim());
    const chips = await page.$$eval('#chips .chip', els => els.map(e => e.firstChild.textContent.trim()));
    if (JSON.stringify(chips) !== JSON.stringify(arch[i].map(u => u[1]))) problems.push(`Whiteboard, ${reading}: the use cases above the board are not the tours of the full architecture.`);
    for (let k = 0; k < arch[i].length; k++) {
      const [id, name, n] = arch[i][k];
      await page.click(`#chips .chip[data-u="${k}"]`);
      await wait(page, 100);
      await page.click('.tab[data-m="2"]');
      await wait(page, 160);
      for (let s = 0; s < n; s++) {
        const st = await page.evaluate(() => ({ hash: location.hash, title: (document.querySelector('#ctitle') || {}).textContent || '', lit: document.querySelectorAll('#cam .b.hl').length }));
        if (st.hash !== `#forward-${id}-${s + 1}`) problems.push(`Whiteboard, ${reading}, ${name}: step ${s + 1} has the link ${st.hash}.`);
        if (!st.title || !st.lit) problems.push(`Whiteboard, ${reading}, ${name}: step ${s + 1} has no title or lights no part.`);
        if (s < n - 1) { await page.click('#cnext'); await wait(page, 110); }
      }
      if (!(await page.$$eval('#card .rule', r => r.some(x => /^The answer/.test(x.textContent))))) problems.push(`Whiteboard, ${reading}, ${name}: the last step does not give the answer.`);
      walked++;
    }
  }
  return walked;
}
// the version: one number on every page, a mark for a reader who last saw an older one, and the new versions marked in What changed
async function versions(page) {
  const seen = [];
  for (const f of ['index.html', 'whiteboarding.html', 'designer.html', 'sources.html']) {
    await page.goto(url(f), { waitUntil: 'domcontentloaded' });
    await wait(page, 300);
    const v = await page.evaluate(() => { const a = document.getElementById('ver'), m = document.querySelector('meta[name="version"]'); return { chip: a ? a.textContent : '', meta: m ? m.content : '', foot: (document.querySelector('.foot-upd') || {}).textContent || '' }; });
    if (!v.meta || v.chip !== 'v' + v.meta || v.foot.indexOf('Version ' + v.meta + '.') !== 0) problems.push(`${f}: the top bar, the footer and the page data do not show one version.`);
    seen.push(v.meta);
  }
  if (new Set(seen).size !== 1) problems.push('The pages show different versions.');
  await page.evaluate(() => localStorage.setItem('seenVersion', '1.0'));
  await page.goto(url('index.html'), { waitUntil: 'domcontentloaded' });
  await wait(page, 300);
  if (!(await page.$('#ver.fresh'))) problems.push('Version: a reader who last saw version 1.0 gets no mark on the number.');
  await page.click('#ver');
  await wait(page, 700);
  const notes = await page.evaluate(() => ({ at: location.pathname.split('/').pop() + location.hash, rels: document.querySelectorAll('details.rel').length,
    fresh: document.querySelectorAll('details.rel.fresh').length, chip: !!document.querySelector('#ver.fresh'), msg: !document.getElementById('vnew').hidden }));
  if (notes.at !== 'sources.html#changes' || notes.fresh !== notes.rels - 1 || !notes.msg || notes.chip) problems.push('Version: What changed does not mark the versions that are new since version 1.0, or the mark stays on the number.');
  await page.goto(url('whiteboarding.html'), { waitUntil: 'domcontentloaded' });
  await wait(page, 300);
  if (await page.$('#ver.fresh')) problems.push('Version: the mark comes back after What changed was read.');
  return seen[0];
}
// the flow sheet starts from decision 1; Reset clears the session, gives it back once, and puts the whole whiteboard back
async function resetAndFlows(page) {
  await page.goto(url('whiteboarding.html', '#back-1'), { waitUntil: 'domcontentloaded' });
  await wait(page, 600);
  await page.evaluate(() => localStorage.removeItem('wbRecord'));
  await page.reload({ waitUntil: 'domcontentloaded' });
  await wait(page, 800);
  const state = () => page.evaluate(() => ({
    decided: document.querySelectorAll('#dots .dot.dec').length, reset: !!document.querySelector('#dots [data-reset]'), undo: !!document.querySelector('#card [data-undo]'),
    flows: (JSON.parse(localStorage.getItem('wbRecord') || '{"f":[]}').f || []).length, reading: document.getElementById('vsumt').textContent }));
  if ((await state()).reset) problems.push('Reset: offered on a whiteboard that has nothing to reset.');
  const opts = await page.$$('#card .ropt');
  await opts[0].click();
  await opts[1].click();
  await wait(page, 200);
  await page.click('#card [data-recopen="flows"]');
  await wait(page, 300);
  const offer = await page.$eval('#flowcon', b => (b.hidden ? 0 : +b.textContent.replace(/\D/g, '')));
  if (offer !== 2) problems.push(`Flow sheet: with two consumers chosen it offers ${offer} rows.`);
  await page.click('#flowcon');
  await wait(page, 200);
  const sheet = await page.evaluate(() => ({ rows: document.querySelectorAll('#flowbody tr').length, ok: document.getElementById('flowchk').classList.contains('ok') }));
  if (sheet.rows !== 2 || !sheet.ok) problems.push('Flow sheet: a row per consumer did not leave every chosen consumer with a flow.');
  await page.click('#dlgin .x');
  await wait(page, 150);
  await page.click('#dots [data-reset]');
  await wait(page, 250);
  await page.click('#rstdec');
  await wait(page, 500);
  let st = await state();
  if (st.decided || st.flows || !st.undo) problems.push('Reset: Clear decisions left a decision or a flow, or offers no undo.');
  await page.click('#card [data-undo]');
  await wait(page, 500);
  st = await state();
  if (st.decided !== 1 || st.flows !== 2) problems.push('Reset: Undo did not bring the session back.');
  await page.click('#vsum');
  await page.click('#pick .ib[data-i="1"]');
  await wait(page, 200);
  await page.click('#vsum');
  await page.click('#dots [data-reset]');
  await wait(page, 250);
  await page.click('#rstall');
  await wait(page, 600);
  st = await state();
  if (st.decided || st.flows || !/^Cross-industry/.test(st.reading)) problems.push('Reset: Reset the whiteboard did not put the first reading and an empty session back.');
  await page.evaluate(() => localStorage.removeItem('wbRecord'));
}
// one session from the first decision to the designer, with a location picked: the progress line counts, a rule shows, Finish opens Your session,
// the session arrives in the designer, and a decision changed there goes back
async function session(page) {
  await page.goto(url('whiteboarding.html?country=eu#back-1'), { waitUntil: 'domcontentloaded' });
  await wait(page, 600);
  await page.evaluate(() => localStorage.removeItem('wbRecord'));
  await page.reload({ waitUntil: 'domcontentloaded' });
  await wait(page, 900);
  const steps = await page.evaluate(() => JSON.parse(document.getElementById('wbdata').textContent).steps.length);
  let withRules = 0;
  for (let i = 0; i < steps; i++) {
    await page.click('#card .ropt');
    await wait(page, 150);
    if (await page.$('#card .rline [data-rules]')) withRules++;
    const decided = await page.$$eval('#dots .dot.dec', d => d.length);
    if (decided !== i + 1) problems.push(`Whiteboard session: after decision ${i + 1} the progress line shows ${decided} decided.`);
    await page.click('#cnext');
    await wait(page, 250);
  }
  if (!withRules) problems.push('Whiteboard session: with the EU picked, no decision listed a rule.');
  for (let k = 0; k < 40; k++) {
    const last = /^Finish/.test(await page.$eval('#cnext', b => b.textContent));
    await page.click('#cnext');
    await wait(page, 200);
    if (last) break;
  }
  if (!(await page.$eval('#dlg', d => d.open && /Your session/.test(d.innerText)))) problems.push('Whiteboard session: Finish did not open Your session.');
  await page.click('#recdz');
  await wait(page, 2500);
  const arrived = await page.evaluate(() => !!document.querySelector('#pan-guide .dzsess') && document.querySelectorAll('#dzsvg g[data-cid]').length);
  if (!arrived) problems.push('Designer: the whiteboard session did not arrive.');
  const before = await page.evaluate(() => localStorage.getItem('wbRecord'));
  const parts = await page.$$eval('#dzsvg g[data-cid]', gs => gs.map(g => { const r = g.getBoundingClientRect(); return [r.x + Math.min(r.width / 2, 30), r.y + Math.min(r.height / 2, 12)]; }));
  let changed = false;
  for (const [x, y] of parts.slice(0, 25)) {
    await page.mouse.click(x, y);
    await wait(page, 120);
    const b = await page.$('#pan-guide [data-act="dec"][aria-pressed="false"]');
    if (!b) continue;
    await b.click();
    await wait(page, 300);
    changed = (await page.evaluate(() => localStorage.getItem('wbRecord'))) !== before;
    break;
  }
  if (!changed) problems.push('Designer: a decision changed there did not reach the whiteboard session.');
  await page.evaluate(() => localStorage.removeItem('wbRecord'));
  return steps;
}

async function detailed(page) {
  await page.goto(url('index.html', '?ind=banking&lines=detailed&country=ae'), { waitUntil: 'domcontentloaded' });
  await wait(page, 900);
  const chips = await page.$$eval('#chips .chip', els => els.filter(e => !e.hidden).length);
  let steps = 0;
  for (let k = 0; k < chips - 1; k++) {
    await page.click(`#chips .chip[data-u="${k}"]`);
    await wait(page, 250);
    const name = await page.$eval('#tname', e => e.textContent.trim()).catch(() => '');
    for (let s = 0; s < 20; s++) {
      await page.focus('#cv');
      await page.keyboard.press('ArrowRight');
      await wait(page, 160);
      const label = await page.$eval('#tstep', e => e.textContent.trim()).catch(() => '');
      if (/^Summary/.test(label)) break;
      const tabs = await page.$$eval('#tcard .dvt [role=tab]', els => els.length);
      if (tabs !== 4) { problems.push(`Detailed lines, ${name}, ${label}: the step card has ${tabs} tabs, not 4.`); continue; }
      for (const t of ['parts', 'run', 'rules', 'conn']) { await page.click(`#tcard [data-tab="${t}"]`); await wait(page, 40); }
      const lit = await page.$$eval('#dl .dle.on', els => els.length);
      const rows = await page.$$eval('#tcard .crow[data-line]', els => els.length);
      const more = await page.$('#tcard [data-act=morelines]');
      if (!more && rows !== lit) problems.push(`Detailed lines, ${name}, ${label}: the card lists ${rows} connections and the diagram lights ${lit}.`);
      if (rows) {
        await page.click('#tcard .crow[data-line]');
        await wait(page, 80);
        const open = await page.$eval('#tcard .tdetail', e => !e.hidden && /Connection/.test(e.textContent)).catch(() => false);
        if (!open) problems.push(`Detailed lines, ${name}, ${label}: a connection did not open.`);
        await page.click('#tcard [data-act=hidedetail]');
        await wait(page, 80);
      }
      steps++;
    }
    await page.keyboard.press('Escape');
    await wait(page, 100);
  }
  if (!steps) problems.push('Detailed lines: no step was walked.');
  return steps;
}

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH || undefined,
    args: process.env.CHROME_ARGS ? process.env.CHROME_ARGS.split(' ') : [],
  });
  const page = await (await browser.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
  page.on('pageerror', e => problems.push('Script error: ' + e.message));
  page.on('console', m => {
    if (m.type() === 'error' && !/Failed to load resource|ERR_/.test(m.text())) problems.push('Console error: ' + m.text().slice(0, 300));
  });
  const a = await tours(page, '');
  await rulesPointer(page);
  const b = await tours(page, 'self');
  const g = await guides(page);
  const p = await reference(page);
  const s = await sources(page);
  const c = await countriesWalk(page);
  const d = await detailed(page);
  const u = await walks(page);
  await resetAndFlows(page);
  const ver = await versions(page);
  const w = await session(page);
  await browser.close();
  console.log(`Walked ${a} tours in the default view and ${b} in the self-managed view, stepped through ${d} steps with detailed lines on, opened ${g} decision guides, walked ${u} use cases on the whiteboard, started a flow sheet and reset it, found version ${ver} on every page, loaded ${p} parts into the designer, followed ${s} Source links, read ${c} rule cards across the locations, and took a whiteboard session of ${w} decisions through to the designer and back.`);
  if (problems.length) {
    console.log(`${problems.length} problem${problems.length === 1 ? '' : 's'}:`);
    for (const x of problems) console.log(' - ' + x);
    process.exit(1);
  }
  console.log('No script errors, every tour reaches its summary, the full reference passes its own review, and every Source link shows its claims.');
})().catch(e => { console.error(e); process.exit(1); });
