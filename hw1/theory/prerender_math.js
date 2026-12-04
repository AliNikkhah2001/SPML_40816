#!/usr/bin/env node
/* Build-time math typesetting for the theory-solution pages.
 *
 * stdin : the generated HTML (math still written as $...$, $$...$$, \(...\), \[...\])
 * stdout: the same HTML with every formula replaced by inline SVG (MathJax SVG, one shared glyph
 *         cache per page), so the page needs no JavaScript and no web fonts to show its math.
 * env   : MJ_MACROS = JSON object of TeX macros (same table the runtime config used)
 * needs : npm install mathjax-full@3.2.2   (see package.json next to this file)
 * exit  : 0 on success, 2 if any formula failed to typeset (details on stderr).
 */
'use strict';
const fs = require('fs');
const path = require('path');

function load(name) {
  try { return require(name); } catch (e) { /* fall through */ }
  const extra = (process.env.MJ_NODE_PATH || '').split(path.delimiter).filter(Boolean);
  for (const base of extra) {
    try { return require(path.join(base, name)); } catch (e) { /* next */ }
  }
  throw new Error('cannot load ' + name + ' (run: npm install mathjax-full@3.2.2)');
}

const { mathjax } = load('mathjax-full/js/mathjax.js');
const { TeX } = load('mathjax-full/js/input/tex.js');
load('mathjax-full/js/input/tex/AllPackages.js');   // registers every TeX package; 'packages' below selects
const { SVG } = load('mathjax-full/js/output/svg.js');
const { liteAdaptor } = load('mathjax-full/js/adaptors/liteAdaptor.js');
const { RegisterHTMLHandler } = load('mathjax-full/js/handlers/html.js');

const macros = JSON.parse(process.env.MJ_MACROS || '{}');
const adaptor = liteAdaptor({ fontSize: 16 });
RegisterHTMLHandler(adaptor);
const tex = new TeX({
  packages: ['base', 'ams', 'newcommand', 'configmacros', 'noundefined', 'autoload'],
  macros,
  formatError(jax, err) { throw err; },
});
const svg = new SVG({ fontCache: 'global' });
const doc = mathjax.document('', { InputJax: tex, OutputJax: svg });

const unesc = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#x27;|&#39;/g, "'").replace(/&amp;/g, '&');
let errors = 0, count = 0;
function typeset(src, display, where) {
  const tx = unesc(src).trim();
  try {
    const node = doc.convert(tx, { display });
    count++;
    return adaptor.outerHTML(node);
  } catch (e) {
    errors++;
    process.stderr.write('MATH ERROR (' + where + '): ' + e.message + '\n  ' + tx.slice(0, 200) + '\n');
    return '<span class="math-error">' + src + '</span>';
  }
}

// Find the closing delimiter the way MathJax's own scanner does: braces nest, so a "$n$"
// inside \text{...} does not end the outer formula, and "\$" is an escaped dollar.
function findEnd(t, from, close) {
  let depth = 0;
  for (let i = from; i < t.length; i++) {
    const c = t[i];
    if (c === '\\') {
      if (depth === 0 && close[0] === '\\' && t.startsWith(close, i)) return i;
      i++; continue;
    }
    if (c === '{') depth++;
    else if (c === '}') { if (depth > 0) depth--; }
    else if (depth === 0 && t.startsWith(close, i)) return i;
  }
  return -1;
}
const OPEN = [['$$', '$$', true], ['\\[', '\\]', true], ['\\(', '\\)', false], ['$', '$', false]];

function processText(t, where) {
  let out = '', pos = 0, i = 0;
  const esc = (s) => s.replace(/\\\$/g, '$');          // processEscapes: \$ -> $
  while (i < t.length) {
    if (t[i] === '\\' && t[i + 1] === '$') { i += 2; continue; }   // escaped dollar is plain text
    let hit = null;
    for (const [o, c, disp] of OPEN) if (t.startsWith(o, i)) { hit = [o, c, disp]; break; }
    if (!hit) { i++; continue; }
    const [o, c, disp] = hit;
    const end = findEnd(t, i + o.length, c);
    if (end < 0 || end === i + o.length) { i += o.length; continue; }
    out += esc(t.slice(pos, i)) + typeset(t.slice(i + o.length, end), disp, where);
    i = pos = end + c.length;
  }
  return out + esc(t.slice(pos));
}

const html = fs.readFileSync(0, 'utf8');
const parts = html.split(/(<!--[\s\S]*?-->|<[^>]+>)/);
const SKIP = new Set(['script', 'style', 'textarea', 'pre', 'code', 'noscript']);
let skip = null, out = [], consumed = 0;
for (const p of parts) {
  const startAt = consumed; consumed += p.length;
  if (p.startsWith('<!--')) { out.push(p); }
  else if (p.startsWith('<')) {
    const m = /^<(\/?)([a-zA-Z0-9]+)/.exec(p);
    if (m) {
      const name = m[2].toLowerCase();
      if (!m[1] && SKIP.has(name) && !/\/>$/.test(p)) skip = name;
      else if (m[1] && skip === name) skip = null;
    }
    out.push(p);
  } else if (skip) { out.push(p); }
  else { out.push(processText(p, 'line ' + (html.slice(0, startAt).split('\n').length))); }
}
let res = out.join('');
const sheet = adaptor.textContent(svg.styleSheet(doc));
const cacheEl = svg.pageElements(doc);
const cacheTag = cacheEl ? adaptor.outerHTML(cacheEl) : '';
const styleTag = '<style id="MJX-SVG-styles">\n' + sheet + '\n</style>';
if (/<!--MJ-RUNTIME-->[\s\S]*?<!--\/MJ-RUNTIME-->/.test(res)) {
  res = res.replace(/<!--MJ-RUNTIME-->[\s\S]*?<!--\/MJ-RUNTIME-->/, () => count ? styleTag : '');
} else {
  res = res.replace('</head>', () => styleTag + '\n</head>');
}
if (cacheTag && count) res = res.replace(/<body[^>]*>/, (b) => b + '\n' + cacheTag);
process.stderr.write('prerender_math: ' + count + ' formulas typeset, ' + errors + ' errors\n');
process.exitCode = errors ? 2 : 0;
process.stdout.write(res);   // let node flush the pipe before exiting
