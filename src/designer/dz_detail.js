/* Detailed lines for the full architecture page, computed when the page is built.
   Reads {nodes, edges} as JSON on stdin and writes {W, H, nodes, lines} as JSON on stdout.
   The layout keeps the page's arrangement: every row and column stays in order and aligned,
   and gaps widen just enough for the part-to-part lines to run beside each other.
   Usage: node dz_detail.js < input.json > output.json */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const ctx = { console, Math, JSON, Set, Map, Object, Array, String, Number };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'dz_route.js'), 'utf8') + '\nglobalThis.API={routes,openUp,isGroup,rounded,setRO:o=>{RO=o},reset:()=>{routeKey=""}};', ctx);
const { routes, openUp, isGroup, rounded, setRO, reset } = ctx.API;

const IN = JSON.parse(fs.readFileSync(0, 'utf8'));
const GAP = IN.gap || { inner: [46, 40], top: [76, 64] };

/* inside one layer: columns and rows keep their order; each gap between them grows to at least the minimum */
function stretch(kids, ax, min, fill) {
  const sz = ax === 'x' ? 'w' : 'h';
  const starts = [...new Set(kids.map(n => n[ax]))].sort((a, b) => a - b);
  const shift = [0];
  for (let k = 0; k < starts.length - 1; k++) {
    const end = Math.max(...kids.filter(n => n[ax] <= starts[k] && n[ax] + n[sz] <= starts[k + 1] + .5).map(n => n[ax] + n[sz]));
    const gap = starts[k + 1] - end;
    shift.push(shift[k] + Math.max(0, min - gap) + (fill || 0));
  }
  const f = v => { let k = 0; while (k + 1 < starts.length && starts[k + 1] <= v + .01) k++; return v + shift[k]; };
  kids.forEach(n => { const a = f(n[ax]), e = f(n[ax] + n[sz]); n[ax] = a; n[sz] = e - a; });
  return shift[shift.length - 1];
}
function layout(nodes) {
  const by = {};
  nodes.forEach(n => { (by[n.p || ''] = by[n.p || ''] || []).push(n); });
  const O = {};
  nodes.forEach(n => { O[n.id] = { x: n.x, y: n.y, w: n.w, h: n.h }; });
  /* 1. inside each layer */
  nodes.filter(isGroup).forEach(g => {
    const K = by[g.id] || [];
    if (!K.length) return;
    g.w += stretch(K, 'x', GAP.inner[0]);
    g.h += stretch(K, 'y', GAP.inner[1]);
  });
  /* 2. the top level: push apart, keeping items that started on the same line on the same line */
  const top = by[''];
  const move = (n, dx, dy) => { n.x += dx; n.y += dy; (by[n.id] || []).forEach(k => { k.x += dx; k.y += dy; }); };
  ['x', 'y'].forEach(ax => {
    const sz = ax === 'x' ? 'w' : 'h', o = ax === 'x' ? 'y' : 'x', osz = ax === 'x' ? 'h' : 'w', min = ax === 'x' ? GAP.top[0] : GAP.top[1];
    /* starts within a few pixels of each other count as one line */
    const key = {}, starts = [...new Set(top.map(n => O[n.id][ax]))].sort((a, b) => a - b);
    let rep = null;
    starts.forEach(v => { if (rep === null || v - rep > 12) rep = v; key[v] = rep; });
    const lines = [...new Set(Object.values(key))];
    lines.forEach(l => {
      const row = top.filter(n => key[O[n.id][ax]] === l);
      let at = l;
      top.forEach(a => {
        if (key[O[a.id][ax]] >= l) return;
        row.forEach(b => {
          const A = O[a.id], B = O[b.id];
          if (A[ax] + A[sz] > B[ax] + .5) return;
          if (Math.min(A[o] + A[osz], B[o] + B[osz]) - Math.max(A[o], B[o]) <= 0) return;
          at = Math.max(at, a[ax] + a[sz] + Math.max(min, B[ax] - (A[ax] + A[sz])));
        });
      });
      row.forEach(n => move(n, ax === 'x' ? at - n.x : 0, ax === 'y' ? at - n.y : 0));
      /* items on one line that had the same size keep the same size */
      const same = {};
      row.forEach(n => { (same[O[n.id][sz]] = same[O[n.id][sz]] || []).push(n); });
      Object.values(same).forEach(G => { const m = Math.max(...G.map(n => n[sz])); G.forEach(n => grow(n, ax, m - n[sz])); });
    });
  });
  /* 3. items that reached the right edge of the page still do, with their parts spread evenly */
  const R0 = Math.max(...top.map(n => O[n.id].x + O[n.id].w)), R1 = Math.max(...top.map(n => n.x + n.w));
  top.filter(n => O[n.id].x + O[n.id].w === R0).forEach(n => grow(n, 'x', R1 - (n.x + n.w)));
  function grow(n, ax, d) {
    if (d <= 0) return;
    const sz = ax === 'x' ? 'w' : 'h', K = by[n.id] || [];
    const cols = [...new Set(K.map(k => k[ax]))].length;
    if (ax === 'x' && cols > 1) stretch(K, ax, 0, d / (cols - 1));
    n[sz] += d;
  }
  /* 4. start the drawing at the page's own margin */
  const x0 = Math.min(...top.map(n => n.x)), y0 = Math.min(...top.map(n => n.y));
  nodes.forEach(n => { n.x += 20 - x0; n.y += 20 - y0; });
}

const nodes = IN.nodes.map(n => Object.assign({}, n)), edges = IN.edges;
setRO({ spacing: 'standard', nolabels: false, title: IN.title || 9000, titleH: IN.titleH || 52 });
const O = {};
nodes.forEach(n => { O[n.id] = n.x + n.w; });
const RIGHT = Math.max(...nodes.filter(n => !n.p).map(n => O[n.id]));
layout(nodes);
openUp(nodes, edges, 4);
/* opening up can move the right edge: items that reached it before reach it again */
const R1 = Math.max(...nodes.filter(n => !n.p).map(n => n.x + n.w));
nodes.filter(n => !n.p && O[n.id] === RIGHT).forEach(n => { n.w = R1 - n.x; });
reset();
const R = routes(nodes, edges);
/* a label that cannot sit clear of the parts stays in the line's tooltip instead */
const parts = nodes.filter(n => !isGroup(n));
Object.values(R).forEach(r => {
  if (!r.lab) return;
  const x0 = r.lab[0] - r.lw / 2, x1 = r.lab[0] + r.lw / 2, y0 = r.lab[1] - r.lh / 2, y1 = r.lab[1] + r.lh / 2;
  if (parts.some(n => x0 < n.x + n.w - 1 && x1 > n.x + 1 && y0 < n.y + n.h - 1 && y1 > n.y + 1)) r.lab = null;
});
/* keep everything, lines and labels included, inside the drawing with a margin */
let X0 = 1e9, Y0 = 1e9, X1 = -1e9, Y1 = -1e9;
const take = (x, y) => { X0 = Math.min(X0, x); Y0 = Math.min(Y0, y); X1 = Math.max(X1, x); Y1 = Math.max(Y1, y); };
nodes.forEach(n => { take(n.x, n.y); take(n.x + n.w, n.y + n.h); });
Object.values(R).forEach(r => { r.pts.forEach(p => take(p[0], p[1])); if (r.lab) { take(r.lab[0] - r.lw / 2, r.lab[1] - r.lh / 2); take(r.lab[0] + r.lw / 2, r.lab[1] + r.lh / 2); } });
const dx = 20 - X0, dy = 20 - Y0;
nodes.forEach(n => { n.x += dx; n.y += dy; });
Object.values(R).forEach(r => { r.pts = r.pts.map(p => [p[0] + dx, p[1] + dy]); r.d = rounded(r.pts); if (r.lab) r.lab = [r.lab[0] + dx, r.lab[1] + dy]; });
const r1 = v => Math.round(v * 10) / 10;
const out = {
  W: Math.ceil(X1 + dx + 20), H: Math.ceil(Y1 + dy + 20),
  nodes: Object.fromEntries(nodes.map(n => [n.id, [r1(n.x), r1(n.y), r1(n.w), r1(n.h)]])),
  lines: edges.filter(e => R[e.id]).map(e => {
    const r = R[e.id];
    return { id: e.id, d: r.d, pts: r.pts.map(p => [r1(p[0]), r1(p[1])]), lab: r.lab ? [r1(r.lab[0]), r1(r.lab[1]), r1(r.lw), r.lh, r.ls] : null, over: r.over };
  }),
};
process.stdout.write(JSON.stringify(out));
