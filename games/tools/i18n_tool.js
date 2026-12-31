#!/usr/bin/env node
/* i18n_tool.js: English UI for the CrazyGames web copies (the Android apps keep their Roman Urdu text).
   Works on COPIES made by build_web.py; never point it at the game source folders when using "apply".

     node i18n_tool.js scan  <file ...> [--all] [--json out.json]   list UI text segments (Roman Urdu ones; --all: every one)
     node i18n_tool.js apply --dict a.json[,b.json] [--report r.json] <file ...>   translate the files in place

   A "segment" is a piece of user-visible text found in
     - a JS string literal or template-literal part (whole value, trimmed), found with the acorn tokenizer, so only
       real string literals are touched (never identifiers, regexes or comments);
     - if the whole value is not in the dictionary: each text run between HTML tags inside it, then each line;
     - HTML markup text nodes and title / placeholder / aria-label / alt / value attributes outside <script>.
   Dictionary: { "exact source text": "English", ... } (keys are trimmed; leading / trailing spaces of the source are
   kept). A key starting with "@raw:" is a raw source patch instead: {"@raw:<exact source substring>": "<new source>"}
   applied before the segment pass (each must be found, or it is reported as unused).
   Occurrences that look like ids are never replaced: object keys ({'x': ..}), obj['x'], getItem/setItem/
   getElementById/querySelector/classList/createElement/addEventListener/dataset arguments, import paths. */
'use strict';
const fs = require('fs');
const path = require('path');
let acorn;
for (const p of [path.join(__dirname, 'node_modules', 'acorn'), 'acorn', '/opt/node-tools/node_modules/acorn']) {
  try { acorn = require(p); break; } catch (e) { }
}
if (!acorn) { console.error('acorn not found'); process.exit(2); }

const UW = JSON.parse(fs.readFileSync(path.join(__dirname, 'i18n', 'urdu_words.json'), 'utf8'));
const URDU = new Set(UW.words);
const KEEP = new RegExp('\\b(' + UW.keep.map(k => k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')\\b', 'gi');
const URDU_SCRIPT = /[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]/;
let KEEPW = new Set();
function urduWords(t) {
  const out = [];
  for (const w of t.replace(/<[^>]*>|&[a-z#0-9]+;|\$\{[^}]*\}/gi, ' ').replace(KEEP, ' ').match(/[A-Za-z']+/g) || []) {
    const lw = w.toLowerCase().replace(/^'+|'+$/g, '');
    if (URDU.has(lw) && !KEEPW.has(lw)) out.push(w);
  }
  return out;
}
const isUrdu = t => URDU_SCRIPT.test(t) || urduWords(t).length > 0;

// ------------------------------------------------------------------------------------------------ JS literals
const ID_FUNCS = new Set(['getItem', 'setItem', 'removeItem', 'getElementById', 'querySelector', 'querySelectorAll',
  'getElementsByClassName', 'getElementsByTagName', 'createElement', 'addEventListener', 'removeEventListener',
  'add', 'remove', 'toggle', 'contains', 'require', 'importScripts', 'getAttribute', 'setAttribute', 'hasAttribute',
  'closest', 'matches', 'getContext', 'fetch', 'open', 'play', 'sfx', 'snd', 'sound', 'playSound', 'tone']);

function jsLiterals(code, base) {
  // returns [{start, end, value, kind:'str'|'tpl', quote, skip:reason|null, cmp:bool}]
  const out = [];
  let toks;
  try {
    toks = [...acorn.tokenizer(code, { ecmaVersion: 'latest', allowHashBang: true, allowReturnOutsideFunction: true, allowAwaitOutsideFunction: true })];
  } catch (e) {
    return { lits: out, error: e.message };
  }
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i], lab = t.type.label;
    if (lab !== 'string' && lab !== 'template') continue;
    if (lab === 'template' && t.start === t.end) continue;
    const prev = toks[i - 1], next = toks[i + 1];
    const pl = prev ? (prev.type.label === 'name' ? 'name:' + prev.value : prev.type.label) : '';
    const nl = next ? next.type.label : '';
    let skip = null, cmp = false;
    if (lab === 'string') {
      const p2 = toks[i - 2];
      if (nl === ':' && (pl === '{' || pl === ',')) skip = 'object key';
      else if (pl === '[' && nl === ']' && p2 && /^(name|\)|\])/.test(p2.type.label)) skip = 'property access';
      else if (pl === '(' && p2 && p2.type.label === 'name' && ID_FUNCS.has(p2.value)) skip = 'id argument of ' + p2.value + '()';
      else if (pl === 'name:from' || pl === 'name:import') skip = 'import';
      if (/^(==|!=|===|!==)$/.test(prev && prev.value) || /^(==|!=|===|!==)$/.test(next && next.value) || pl === 'case' || pl === 'name:case') cmp = true;
      out.push({ start: base + t.start, end: base + t.end, value: t.value, kind: 'str', quote: code[t.start], skip, cmp });
    } else {
      const raw = code.slice(t.start, t.end);
      // cooked value when valid; for our purpose raw text with \` and \$ unescaped is enough
      out.push({ start: base + t.start, end: base + t.end, value: typeof t.value === 'string' ? t.value : raw, raw, kind: 'tpl', quote: '`', skip: null, cmp: false });
    }
  }
  return { lits: out, error: null };
}

function encodeStr(s, q) {
  let r = '';
  for (const ch of s) {
    if (ch === '\\') r += '\\\\';
    else if (ch === q) r += '\\' + q;
    else if (ch === '\n') r += '\\n';
    else if (ch === '\r') r += '\\r';
    else if (ch === '\t') r += '\\t';
    else r += ch;
  }
  return r;
}
function encodeTpl(s) { return s.replace(/\\/g, '\\\\').replace(/`/g, '\\`').replace(/\$\{/g, '\\${'); }

// ------------------------------------------------------------------------------------------------ HTML
function htmlParts(src) {
  // markup regions (outside script/style/comments) and inline JS regions
  const regions = [];   // {kind:'markup'|'js', start, end}
  const re = /<script\b([^>]*)>([\s\S]*?)<\/script\s*>|<style\b[^>]*>[\s\S]*?<\/style\s*>|<!--[\s\S]*?-->/gi;
  let last = 0, m;
  while ((m = re.exec(src))) {
    if (m.index > last) regions.push({ kind: 'markup', start: last, end: m.index });
    if (m[0][1] === 's' || m[0][1] === 'S') {
      if (/^<script/i.test(m[0])) {
        const attrs = m[1] || '';
        const type = (attrs.match(/\btype\s*=\s*["']?([^"'\s>]+)/i) || [])[1] || '';
        const isJs = !/\bsrc\s*=/.test(attrs) && (!type || /javascript|module|ecmascript/i.test(type));
        const cs = m.index + m[0].indexOf('>') + 1;
        if (isJs) regions.push({ kind: 'js', start: cs, end: cs + m[2].length });
      }
    }
    last = re.lastIndex;
  }
  if (last < src.length) regions.push({ kind: 'markup', start: last, end: src.length });
  return regions;
}

const ATTRS = /\b(title|placeholder|aria-label|alt|value|data-tip|data-label|data-t|label)\s*=\s*("([^"]*)"|'([^']*)')/gi;
function markupSegs(src, r) {
  // [{start,end,text}] text nodes and attribute values; start/end cover the trimmed text
  const out = [];
  const s = src.slice(r.start, r.end);
  const tagRe = /<[^>]*>/g;
  let last = 0, m;
  const pushText = (a, b) => {
    const t = s.slice(a, b);
    const lead = t.match(/^\s*/)[0].length, trail = t.match(/\s*$/)[0].length;
    if (t.trim()) out.push({ start: r.start + a + lead, end: r.start + b - trail, text: t.trim(), kind: 'text' });
  };
  while ((m = tagRe.exec(s))) {
    pushText(last, m.index);
    let am;
    ATTRS.lastIndex = 0;
    while ((am = ATTRS.exec(m[0]))) {
      const v = am[3] !== undefined ? am[3] : am[4];
      if (!v || !v.trim()) continue;
      if (am[1].toLowerCase() === 'value' && !/^<input\b[^>]*type\s*=\s*["']?(button|submit)/i.test(m[0])) continue;
      const vs = r.start + m.index + am.index + am[0].indexOf(am[2]) + 1;
      out.push({ start: vs, end: vs + v.length, text: v, kind: 'attr' });
    }
    last = tagRe.lastIndex;
  }
  pushText(last, s.length);
  return out;
}

// ------------------------------------------------------------------------------------------------ dictionary lookup
const norm = t => t.replace(/\s+/g, ' ').trim();
function makeLookup(dict) {
  const m = new Map();
  for (const [k, v] of Object.entries(dict)) if (!k.startsWith('@')) m.set(norm(k), v);
  return m;
}

// translate a text value: whole, then HTML text runs, then lines. returns {out, used:[keys], left:[segments]}
function translateValue(v, L, allowSplit) {
  const used = [];
  const whole = norm(v);
  if (!whole) return { out: v, used, changed: false };
  if (L.has(whole)) {
    const lead = v.match(/^\s*/)[0], trail = v.match(/\s*$/)[0];
    used.push(whole);
    return { out: lead + L.get(whole) + trail, used, changed: true };
  }
  if (!allowSplit) return { out: v, used, changed: false };
  let changed = false;
  const tryPiece = piece => {
    const n = norm(piece);
    if (n && L.has(n)) {
      used.push(n); changed = true;
      const lead = piece.match(/^\s*/)[0], trail = piece.match(/\s*$/)[0];
      return lead + L.get(n) + trail;
    }
    return null;
  };
  // split on tags and on ${...} expressions (template parts are already split by the tokenizer)
  if (/<[a-zA-Z\/][^>]*>/.test(v)) {
    const parts = v.split(/(<[^>]*>)/);
    const out = parts.map(p => (p.startsWith('<') && p.endsWith('>')) ? p : (tryPiece(p) ?? splitLines(p)));
    return { out: out.join(''), used, changed };
  }
  function splitLines(p) {
    if (!/\n|\s[·|•–—]\s/.test(p)) return p;
    return p.split(/(\n|\s[·|•–—]\s)/).map(q => (q === '\n' || /^\s[·|•–—]\s$/.test(q)) ? q : (tryPiece(q) ?? q)).join('');
  }
  const o = splitLines(v);
  return { out: o, used, changed };
}

// ------------------------------------------------------------------------------------------------ scan / apply on one file
function fileSegments(src, isHtml) {
  // [{kind, start, end, value, lit?}] all text pieces (for scan)
  const segs = [];
  const errors = [];
  const regions = isHtml ? htmlParts(src) : [{ kind: 'js', start: 0, end: src.length }];
  for (const r of regions) {
    if (r.kind === 'markup') {
      for (const s of markupSegs(src, r)) segs.push({ kind: 'html-' + s.kind, start: s.start, end: s.end, value: s.text });
    } else {
      const { lits, error } = jsLiterals(src.slice(r.start, r.end), r.start);
      if (error) errors.push('js parse @' + r.start + ': ' + error);
      for (const l of lits) {
        // data, not UI: very long literals and literals on very long lines (map / name tables, minified shaders)
        const ls = src.lastIndexOf('\n', l.start) + 1, le0 = src.indexOf('\n', l.end), le = le0 < 0 ? src.length : le0;
        if (l.end - l.start > 3000 || le - ls > 5000) continue;
        segs.push({ kind: 'js-' + l.kind, start: l.start, end: l.end, value: l.value, lit: l });
      }
    }
  }
  return { segs, errors };
}

function applyFile(src, isHtml, dict, L, stats) {
  // raw patches first
  for (const [k, v] of Object.entries(dict)) {
    if (!k.startsWith('@raw:')) continue;
    const f = k.slice(5);
    const n = src.split(f).length - 1;
    if (n) { src = src.split(f).join(v); stats.used[k] = (stats.used[k] || 0) + n; }
  }
  const { segs, errors } = fileSegments(src, isHtml);
  stats.errors.push(...errors);
  const edits = [];
  for (const s of segs) {
    if (s.kind.startsWith('html-')) {
      const r = translateValue(s.value, L, true);
      if (r.changed) {
        let o = r.out;
        if (s.kind === 'html-attr') o = o.replace(/"/g, '&quot;');
        edits.push([s.start, s.end, o]); r.used.forEach(k => stats.used[k] = (stats.used[k] || 0) + 1);
      }
      continue;
    }
    const l = s.lit;
    if (l.kind === 'str') {
      const r = translateValue(l.value, L, true);
      if (!r.changed) continue;
      if (l.skip) { stats.skipped.push(l.skip + ': ' + JSON.stringify(l.value).slice(0, 80)); continue; }
      if (l.cmp) stats.cmp.push(JSON.stringify(l.value).slice(0, 80));
      edits.push([l.start, l.end, l.quote + encodeStr(r.out, l.quote) + l.quote]);
      r.used.forEach(k => stats.used[k] = (stats.used[k] || 0) + 1);
    } else {
      // template part: translate the cooked text, write it back escaped
      const r = translateValue(l.value, L, true);
      if (!r.changed) continue;
      edits.push([l.start, l.end, encodeTpl(r.out)]);
      r.used.forEach(k => stats.used[k] = (stats.used[k] || 0) + 1);
    }
  }
  edits.sort((a, b) => b[0] - a[0]);
  for (const [a, b, t] of edits) src = src.slice(0, a) + t + src.slice(b);
  stats.replacements += edits.length;
  return src;
}

function leftovers(src, isHtml) {
  const { segs } = fileSegments(src, isHtml);
  const out = [];
  for (const s of segs) {
    if (s.lit && s.lit.skip) continue;
    const v = norm(s.value);
    if (v && isUrdu(v) && looksUi(v)) out.push(v);
  }
  return out;
}

// heuristics: is a literal likely user-visible text (and not code / ids / css / shader / data)?
function looksUi(v) {
  if (URDU_SCRIPT.test(v)) return true;
  if (v.length > 600) return false;
  if (/^[a-z0-9_$.\-\/]+$/.test(v) && !/\s/.test(v)) return urduWords(v).length > 0 && v.length > 2;   // single lowercase word: maybe
  v = v.replace(/&[a-z]+;|&#\d+;/gi, ' ');
  if (/(^|\s)(function|return|var|let|const)\s|=>|[{};]\s*$|^\s*[.#][\w-]+\s*\{|rgba?\(|#[0-9a-f]{6}\b|\bpx\b|\bvec[234]\b|gl_/.test(v)) return false;
  return true;
}

// ------------------------------------------------------------------------------------------------ CLI
function main() {
  const a = process.argv.slice(2);
  const cmd = a.shift();
  const opt = k => { const i = a.indexOf(k); if (i < 0) return null; const v = a[i + 1]; a.splice(i, 2); return v; };
  if (cmd === 'scan') {
    const all = a.includes('--all'); if (all) a.splice(a.indexOf('--all'), 1);
    const jsonOut = opt('--json');
    const dictF = opt('--dict');
    const L = dictF ? makeLookup(Object.assign({}, ...dictF.split(',').map(f => JSON.parse(fs.readFileSync(f, 'utf8'))))) : new Map();
    const res = {};
    for (const f of a) {
      const src = fs.readFileSync(f, 'utf8');
      const { segs, errors } = fileSegments(src, /\.html?$/i.test(f));
      if (errors.length) console.error(f, errors);
      for (const s of segs) {
        if (s.lit && s.lit.skip) continue;
        // with split: report the pieces that are not translated
        const pieces = [];
        const v = s.value;
        if (L.has(norm(v))) continue;
        if (/<[a-zA-Z\/][^>]*>/.test(v)) v.split(/<[^>]*>/).forEach(p => pieces.push(p)); else if (/\n/.test(v)) v.split('\n').forEach(p => pieces.push(p)); else pieces.push(v);
        for (const p of pieces) {
          const n = norm(p);
          if (!n || L.has(n)) continue;
          if (!(all ? /[A-Za-z]{2}/.test(n) && looksUi(n) : isUrdu(n) && looksUi(n))) continue;
          const k = n;
          const e = res[k] || (res[k] = { n: 0, files: new Set(), kinds: new Set(), ctx: src.slice(Math.max(0, s.start - 70), Math.min(src.length, s.end + 50)).replace(/\s+/g, ' ') });
          e.n++; e.files.add(path.basename(f)); e.kinds.add(s.kind + (s.lit && s.lit.cmp ? '(cmp)' : ''));
        }
      }
    }
    const list = Object.entries(res).map(([k, e]) => ({ text: k, n: e.n, files: [...e.files], kinds: [...e.kinds], ctx: e.ctx }));
    if (jsonOut) fs.writeFileSync(jsonOut, JSON.stringify(list, null, 1));
    else for (const e of list) console.log(JSON.stringify(e.text) + '  #' + e.n + ' ' + e.kinds.join(','));
    console.error(list.length + ' segments');
    return;
  }
  if (cmd === 'apply') {
    const dictF = opt('--dict');
    const repF = opt('--report');
    const dicts = dictF.split(',').filter(Boolean).map(f => JSON.parse(fs.readFileSync(f, 'utf8')));
    const dict = Object.assign({}, ...dicts);
    const keepSeg = new Set(dicts.flatMap(d => d['@keep'] || []).map(norm));
    KEEPW = new Set(dicts.flatMap(d => d['@keep_words'] || []).map(w => w.toLowerCase()));
    const L = makeLookup(dict);
    const stats = { replacements: 0, used: {}, skipped: [], cmp: [], errors: [], leftovers: {} };
    for (const f of a) {
      const isHtml = /\.html?$/i.test(f);
      const src = fs.readFileSync(f, 'utf8');
      const out = applyFile(src, isHtml, dict, L, stats);
      if (out !== src) fs.writeFileSync(f, out);
      const left = leftovers(out, isHtml).filter(t => !keepSeg.has(t));
      if (left.length) stats.leftovers[path.basename(f)] = [...new Set(left)];
    }
    const keys = Object.keys(dict).filter(k => !k.startsWith('@') || k.startsWith('@raw:'));
    stats.translated_keys = keys.filter(k => stats.used[k.startsWith('@raw:') ? k : norm(k)]).length;
    stats.unused_raw = keys.filter(k => k.startsWith('@raw:') && !stats.used[k]).map(k => k.slice(0, 100));
    const rep = { replacements: stats.replacements, translated_keys: stats.translated_keys, unused_raw: stats.unused_raw,
      skipped: [...new Set(stats.skipped)], cmp: [...new Set(stats.cmp)], errors: stats.errors, leftovers: stats.leftovers };
    if (repF) fs.writeFileSync(repF, JSON.stringify(rep, null, 1));
    console.log(JSON.stringify({ replacements: rep.replacements, translated_keys: rep.translated_keys, unused_raw: rep.unused_raw.length,
      leftovers: Object.values(rep.leftovers).reduce((n, l) => n + l.length, 0), errors: rep.errors.length }));
    return;
  }
  console.error('usage: i18n_tool.js scan|apply ...'); process.exit(2);
}

if (require.main === module) main();
module.exports = { fileSegments, isUrdu, urduWords, looksUi, makeLookup, translateValue, norm };
