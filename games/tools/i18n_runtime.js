/* i18n.js (CrazyGames web build): English UI fallback. Most text is already translated in the game files at build
   time; this maps any remaining exact Roman Urdu text (DOM text nodes, a few attributes, canvas fillText /
   strokeText / measureText) to English with the same dictionary. Not part of the Android app. */
(function () {
  'use strict';
  var D = __DICT__;
  var M = new Map();
  for (var k in D) if (Object.prototype.hasOwnProperty.call(D, k)) M.set(k, D[k]);
  if (!M.size) return;
  var WS = /\s+/g;
  function tr(s) {
    if (typeof s !== 'string' || s.length < 2 || s.length > 400) return s;
    var t = s.trim(); if (!t) return s;
    var v = M.get(t.indexOf('  ') >= 0 || t.indexOf('\n') >= 0 ? t.replace(WS, ' ') : t);
    if (v === undefined) return s;
    var a = s.indexOf(t);
    return s.slice(0, a) + v + s.slice(a + t.length);
  }
  window.__i18n = tr;
  // canvas text
  try {
    var P = CanvasRenderingContext2D.prototype;
    ['fillText', 'strokeText', 'measureText'].forEach(function (n) {
      var o = P[n]; if (typeof o !== 'function') return;
      P[n] = function (t) {
        if (typeof t === 'string') { var r = tr(t); if (r !== t) { var a = Array.prototype.slice.call(arguments); a[0] = r; return o.apply(this, a); } }
        return o.apply(this, arguments);
      };
    });
  } catch (e) {}
  // DOM text
  var ATTR = ['title', 'placeholder', 'aria-label', 'alt'];
  function fixText(n) { var v = n.nodeValue, r = tr(v); if (r !== v) n.nodeValue = r; }
  function fixEl(el) {
    for (var i = 0; i < ATTR.length; i++) { var a = el.getAttribute && el.getAttribute(ATTR[i]); if (a) { var r = tr(a); if (r !== a) el.setAttribute(ATTR[i], r); } }
    if (el.tagName === 'INPUT' && (el.type === 'button' || el.type === 'submit') && el.value) { var r2 = tr(el.value); if (r2 !== el.value) el.value = r2; }
  }
  function walk(root) {
    if (!root) return;
    if (root.nodeType === 3) { fixText(root); return; }
    if (root.nodeType !== 1 && root.nodeType !== 11 && root.nodeType !== 9) return;
    var tag = root.tagName;
    if (tag === 'SCRIPT' || tag === 'STYLE') return;
    if (root.nodeType === 1) fixEl(root);
    var w = document.createTreeWalker(root, 5, null), n;   // elements + text
    while ((n = w.nextNode())) {
      if (n.nodeType === 3) { var p = n.parentNode; if (p && (p.tagName === 'SCRIPT' || p.tagName === 'STYLE')) continue; fixText(n); }
      else fixEl(n);
    }
  }
  try {
    var mo = new MutationObserver(function (list) {
      for (var i = 0; i < list.length; i++) {
        var m = list[i];
        if (m.type === 'characterData') fixText(m.target);
        else if (m.type === 'attributes') fixEl(m.target);
        else for (var j = 0; j < m.addedNodes.length; j++) walk(m.addedNodes[j]);
      }
    });
    mo.observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTR });
  } catch (e) {}
  function all() { walk(document.body); if (document.title) { var t = tr(document.title); if (t !== document.title) document.title = t; } }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', all); else all();
})();
