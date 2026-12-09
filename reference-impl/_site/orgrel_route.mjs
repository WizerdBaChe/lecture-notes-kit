// orgrel_route.mjs — route and emit relation-map views of an organizer figure with archdiag.
// Input (stdin, JSON): { views: [view, ...] } — archdiag view models whose nodes carry x/y/w/h (placed by
// organizer_figs.py; positions are inputs, never outputs) and optional `href`/`tip`; edges carry no pts.
// Output (stdout, JSON): { results: [{ svg, crossings, diagnostics, warnings } | { failed: [edge ids],
// diagnostics }, ...] } in input order (failed = an edge the router left without a path or label spot) —
// svg is a standalone <svg> element (marker defs inside, nodes wrapped in <a href>); crossings counts the
// routed edge crossings; diagnostics are the router's; warnings are archdiag's layout-legibility warnings.
// The archdiag library is read from ARCHDIAG_DIR, default ~/.claude/tools/archdiag.
import { pathToFileURL } from 'node:url';
import os from 'node:os';
import path from 'node:path';

const dir = process.env.ARCHDIAG_DIR || path.join(os.homedir(), '.claude', 'tools', 'archdiag');
const imp = (f) => import(pathToFileURL(path.join(dir, f)).href);
const { route, applyRoutes } = await imp('route.mjs');
const { viewSvg, DEFS, esc } = await imp('emit.mjs');
const { layoutWarnings } = await imp('layout.mjs');
const { bareCrossings } = await imp('hops.mjs');

const DEFS_INNER = DEFS.slice(DEFS.indexOf('<defs>'), DEFS.indexOf('</defs>') + 7);

function one(view) {
  const grid = view.grid || 8;
  const stub = { ...view, edges: view.edges.map((e) => ({ ...e, pts: e.pts || [[0, 0], [0, 0]] })) };
  const res = route(stub, { grid });
  const routed = applyRoutes(stub, res);
  const unplaced = routed.edges.filter((e) => !Array.isArray(e.pts) || e.pts.length < 2 || (e.pill && !e.pillAt));
  if (unplaced.length) return { failed: unplaced.map((e) => e.id), diagnostics: res.diagnostics || [] };
  const crossings = bareCrossings({ ...routed, crossingStyle: 'plain' }).length;
  let body = viewSvg(routed);
  for (const n of routed.nodes) {
    if (!n.href) continue;
    const open = `<g class="node" data-id="${esc(n.id)}"`;
    const at = body.indexOf(open);
    const end = body.indexOf('</g>', at);
    if (at < 0 || end < 0) continue;
    const tip = n.tip ? `<title>${esc(n.tip)}</title>` : '';
    body = body.slice(0, at) + `<a href="${esc(n.href)}" target="_top">${tip}` + body.slice(at, end + 4) + '</a>' + body.slice(end + 4);
  }
  const [w, h] = view.vb;
  const svg = `<svg class="orgrel-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(view.subtitle)}">${DEFS_INNER}${body}</svg>`;
  const lw = layoutWarnings([routed], grid);
  return { svg, crossings, diagnostics: res.diagnostics || [], warnings: (lw && lw.warnings) || [] };
}

let raw = '';
for await (const chunk of process.stdin) raw += chunk;
const { views } = JSON.parse(raw);
process.stdout.write(JSON.stringify({ results: views.map(one) }));
