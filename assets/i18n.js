/*!
 * Tomo Travel language switch (日本語 ⇔ English).
 * Japanese in the HTML is the source. English comes from /i18n/en/common.json
 * and /i18n/en/pages/<canonical path>.json, keyed by the Japanese text.
 * Default language is Japanese; the visitor's choice is remembered.
 * A page with <link rel="alternate" hreflang="en"> sends the visitor to that page instead.
 * ?lang=en / ?lang=ja picks a language from a link; ?i18n-debug=1 lists missing text.
 */
(function () {
  'use strict';
  if (window.__ttI18n) return;

  var STORE = 'tt-lang';
  var doc = document;
  var root = doc.documentElement;
  var me = doc.currentScript;
  var BASE = '/i18n/en/';
  try { if (me && me.src) BASE = new URL('../i18n/en/', me.src).pathname; } catch (e) { /* keep default */ }

  var JP = /[぀-ヿ㐀-䶿一-鿿豈-﫿ｦ-ﾟ]/;
  var SKIP = { SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, TEMPLATE: 1, TEXTAREA: 1, IFRAME: 1, CANVAS: 1, SVG: 1, MATH: 1, OBJECT: 1, VIDEO: 1, AUDIO: 1 };
  var INLINE = { A: 1, ABBR: 1, B: 1, BDI: 1, BDO: 1, BR: 1, CITE: 1, CODE: 1, DATA: 1, DFN: 1, EM: 1, FONT: 1, I: 1, IMG: 1, KBD: 1,
    MARK: 1, PICTURE: 1, Q: 1, RP: 1, RT: 1, RUBY: 1, S: 1, SAMP: 1, SMALL: 1, SOURCE: 1, SPAN: 1, STRONG: 1, SUB: 1, SUP: 1,
    SVG: 1, TIME: 1, U: 1, VAR: 1, WBR: 1 };
  var ATTRS = ['title', 'alt', 'aria-label', 'placeholder'];
  var params = '';
  try { params = location.search; } catch (e) { /* ignore */ }
  var debug = /[?&]i18n-debug\b/.test(params);

  var textOnly = false; // pages built by a script framework (React) are translated node by node

  function tag(n) { return n.nodeName.toUpperCase(); }
  function norm(s) { return String(s).replace(/\s+/g, ' ').trim(); }
  function skipEl(el) {
    return SKIP[tag(el)] === 1 || el.hasAttribute('data-i18n-skip') || el.getAttribute('translate') === 'no';
  }
  function inSkipped(el) {
    for (var p = el; p && p.nodeType === 1; p = p.parentNode) if (skipEl(p) && tag(p) !== 'SVG') return true;
    return false;
  }

  // Attributes of an iframe, textarea, video... (its title, placeholder) are
  // still translated; only what is inside such elements is left alone.
  function attrSkipped(el) {
    if (el.hasAttribute('data-i18n-skip') || el.getAttribute('translate') === 'no') return true;
    return el.parentNode && el.parentNode.nodeType === 1 ? inSkipped(el.parentNode) : false;
  }

  // ---- finding text ------------------------------------------------------
  // A "block" is the smallest element that holds a run of text with only inline
  // markup inside (a paragraph, heading, link, list item, ...). It is translated
  // as a whole so the English reads naturally; markup inside is kept by the
  // dictionary entry. Loose text next to blocks is translated node by node.
  function blockInfo(el) {
    var direct = false;
    for (var c = el.firstChild; c; c = c.nextSibling) if (c.nodeType === 3 && c.data.trim()) { direct = true; break; }
    if (!direct) return null;
    var texts = [], s = '', ok = true, risky = false;
    (function walk(p) {
      for (var n = p.firstChild; n && ok; n = n.nextSibling) {
        if (n.nodeType === 3) { if (n.data.trim()) texts.push(n); s += n.data; }
        else if (n.nodeType === 1) {
          var t = tag(n);
          if (t === 'SVG') continue;
          if (!INLINE[t] || skipEl(n)) { ok = false; return; }
          if (n.id || n.hasAttribute('data-i18n-keep')) risky = true;
          walk(n);
        }
      }
    })(el);
    if (!ok || !JP.test(s) || (texts.length > 1 && (risky || textOnly))) return null;
    return { key: norm(s), texts: texts };
  }

  function scan(el, out) {
    var info = blockInfo(el);
    if (info) { out.push({ k: 'el', el: el, key: info.key, node: info.texts.length === 1 ? info.texts[0] : null }); return; }
    for (var n = el.firstChild; n; n = n.nextSibling) {
      if (n.nodeType === 3) { if (JP.test(n.data)) out.push({ k: 'text', node: n, key: norm(n.data) }); }
      else if (n.nodeType === 1 && !skipEl(n)) scan(n, out);
    }
  }

  function scanAttrs(el, out) {
    var list = [el].concat(Array.prototype.slice.call(el.querySelectorAll('[title],[alt],[aria-label],[placeholder],input[value]')));
    list.forEach(function (e) {
      if (e.nodeType !== 1 || attrSkipped(e)) return;
      ATTRS.concat(tag(e) === 'INPUT' && /^(submit|button|reset)$/i.test(e.type) ? ['value'] : []).forEach(function (name) {
        var v = e.getAttribute(name);
        if (v && JP.test(v)) out.push({ k: 'attr', el: e, name: name, key: norm(v) });
      });
    });
  }

  function collect(from, opts) {
    var out = [];
    if (opts && 'textOnly' in opts) textOnly = !!opts.textOnly;
    from = from || doc.body;
    if (!from) return out;
    if (from.nodeType === 1) { if (!inSkipped(from)) scan(from, out); scanAttrs(from, out); }
    return out;
  }

  // ---- dictionaries --------------------------------------------------------
  var dict = null, patterns = [], suffixes = [], loading = null, missing = {};

  function pageKey() {
    var link = doc.querySelector('link[rel="canonical"]');
    var path = '/';
    try { path = new URL(link ? link.href : location.href, location.href).pathname; } catch (e) { path = location.pathname || '/'; }
    path = decodeURIComponent(path).replace(/^\/+/, '').replace(/\.html?$/i, '');
    if (path === '' || /\/$/.test(path)) path += 'index';
    return path.toLowerCase();
  }

  function getJSON(url) {
    return fetch(url, { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; });
  }

  function load() {
    if (loading) return loading;
    loading = Promise.all([getJSON(BASE + 'common.json'), getJSON(BASE + 'pages/' + pageKey() + '.json')]).then(function (parts) {
      dict = {};
      patterns = [];
      suffixes = [];
      parts.forEach(function (p) {
        if (p && p.mode === 'text') textOnly = true;
        var t = (p && p.text) || {};
        for (var k in t) if (Object.prototype.hasOwnProperty.call(t, k)) dict[k] = t[k];
        ((p && p.patterns) || []).forEach(function (x) { try { patterns.push([new RegExp(x[0]), x[1]]); } catch (e) { /* skip bad rule */ } });
        ((p && p.suffixes) || []).forEach(function (x) { suffixes.push(x); });
      });
    });
    return loading;
  }

  function lookup(key, inner) {
    if (!key || !dict) return null;
    if (Object.prototype.hasOwnProperty.call(dict, key)) return dict[key];
    for (var i = 0; i < patterns.length; i++) if (patterns[i][0].test(key)) return key.replace(patterns[i][0], patterns[i][1]);
    // "<page title> | とも旅ちゃんねるVLOG": translate the part before the site name.
    for (var j = 0; j < suffixes.length; j++) {
      var sx = suffixes[j][0];
      if (key.length > sx.length && key.slice(-sx.length) === sx) {
        var head = lookup(norm(key.slice(0, -sx.length)), true);
        if (head != null) return asText(head) + suffixes[j][1];
      }
    }
    if (inner) return null;
    if (debug && !missing[key]) { missing[key] = 1; console.warn('[i18n] missing English for:', key); }
    return null;
  }

  // ---- applying and undoing ------------------------------------------------
  var records = [];
  var current = 'ja';
  var observer = null;

  function setText(node, value) {
    var d = node.data;
    records.push({ t: 'text', node: node, v: d });
    node.data = d.match(/^\s*/)[0] + value + d.match(/\s*$/)[0];
  }

  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function strip(s) { var d = doc.createElement('div'); d.innerHTML = s; return d.textContent; }
  // An entry is "English" or {t: "plain English", h: "English with <a>markup</a>"}.
  function asText(v) { return typeof v === 'string' ? v : (v.t != null ? v.t : strip(v.h || '')); }
  function asHtml(v) { return typeof v === 'string' ? v : (v.h != null ? v.h : esc(v.t || '')); }

  function setHtml(el, html) {
    records.push({ t: 'html', el: el, v: el.innerHTML });
    el.innerHTML = html;
  }

  function applyUnits(units) {
    units.forEach(function (u) {
      var v = lookup(u.key);
      if (v == null) { if (debug && u.el && u.k !== 'attr') u.el.setAttribute('data-i18n-missing', ''); return; }
      if (u.k === 'text') setText(u.node, asText(v));
      else if (u.k === 'el') {
        if (u.node) {
          var t = typeof v === 'string' ? v : v.t;
          if (t != null && t.indexOf('<') < 0) setText(u.node, t);
          else setHtml(u.el, asHtml(v));
        } else setHtml(u.el, asHtml(v));
      } else {
        records.push({ t: 'attr', el: u.el, name: u.name, v: u.el.getAttribute(u.name) });
        u.el.setAttribute(u.name, asText(v));
      }
    });
  }

  function translateTitle() {
    var t = norm(doc.title);
    if (!JP.test(t)) return;
    var v = lookup(t);
    if (v != null) { records.push({ t: 'title', v: doc.title }); doc.title = asText(v); }
  }

  function translateAll() {
    applyUnits(collect(doc.body));
    translateTitle();
  }

  function restore() {
    for (var i = records.length - 1; i >= 0; i--) {
      var r = records[i];
      try {
        if (r.t === 'text') r.node.data = r.v;
        else if (r.t === 'html') r.el.innerHTML = r.v;
        else if (r.t === 'attr') { if (r.v == null) r.el.removeAttribute(r.name); else r.el.setAttribute(r.name, r.v); }
        else if (r.t === 'title') doc.title = r.v;
      } catch (e) { /* node gone */ }
    }
    records = [];
  }

  function watch() {
    if (observer || !window.MutationObserver) return;
    observer = new MutationObserver(function (list) {
      if (current !== 'en') return;
      var seen = [];
      list.forEach(function (m) {
        var t = m.type === 'characterData' ? m.target.parentNode : m.target;
        if (!t || t.nodeType !== 1 || seen.indexOf(t) >= 0 || (t.closest && t.closest('.tt-lang'))) return;
        seen.push(t);
      });
      seen.forEach(function (t) {
        if (!doc.contains(t)) return;
        var units = [];
        if (!inSkipped(t)) scan(t, units);
        scanAttrs(t, units);
        applyUnits(units);
      });
      if (doc.title && JP.test(doc.title)) translateTitle();
      observer.takeRecords();
    });
    observer.observe(doc.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  }

  function unwatch() { if (observer) { observer.disconnect(); observer = null; } }

  // ---- switching ------------------------------------------------------------
  function reveal() { root.classList.remove('tt-i18n-wait'); }

  function remember(lang) { try { localStorage.setItem(STORE, lang); } catch (e) { /* private mode */ } }

  function initialLang() {
    var m = params.match(/[?&]lang=(en|ja)\b/i);
    if (m) { remember(m[1].toLowerCase()); return m[1].toLowerCase(); }
    try { var v = localStorage.getItem(STORE); if (v === 'en' || v === 'ja') return v; } catch (e) { /* ignore */ }
    return 'ja';
  }

  function markSwitch() {
    Array.prototype.forEach.call(doc.querySelectorAll('.tt-lang [data-lang]'), function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-lang') === current));
    });
  }

  function setLang(lang, save) {
    lang = lang === 'en' ? 'en' : 'ja';
    if (save !== false) remember(lang);
    if (lang === current) { reveal(); markSwitch(); return Promise.resolve(); }
    if (lang === 'ja') {
      unwatch();
      restore();
      current = 'ja';
      root.setAttribute('lang', 'ja');
      root.setAttribute('data-lang', 'ja');
      markSwitch();
      reveal();
      return Promise.resolve();
    }
    return load().then(function () {
      if (current === 'en') return;
      current = 'en';
      root.setAttribute('lang', 'en');
      root.setAttribute('data-lang', 'en');
      translateAll();
      watch();
      markSwitch();
      reveal();
    });
  }

  var STYLE = '' +
    'html.tt-i18n-wait body{opacity:0!important}' +
    '.tt-lang{all:unset;box-sizing:border-box;position:fixed;left:max(12px,env(safe-area-inset-left));bottom:max(12px,env(safe-area-inset-bottom));' +
    'z-index:2147483000;display:flex;gap:2px;padding:3px;border-radius:999px;background:rgba(15,23,42,.86);' +
    '-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);box-shadow:0 6px 20px rgba(0,0,0,.28);border:1px solid rgba(255,255,255,.18)}' +
    '.tt-lang .tt-lang__btn{all:unset;box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;min-height:34px;padding:0 13px;' +
    'border-radius:999px;color:#e2e8f0;cursor:pointer;font:600 13px/1 system-ui,-apple-system,"Segoe UI","Hiragino Sans","Noto Sans JP",Meiryo,sans-serif;' +
    'letter-spacing:.02em;white-space:nowrap;transition:background-color .15s,color .15s}' +
    '.tt-lang .tt-lang__btn:hover{color:#fff;background:rgba(255,255,255,.12)}' +
    '.tt-lang .tt-lang__btn[aria-pressed="true"]{background:#fff;color:#0f172a}' +
    '.tt-lang .tt-lang__btn:focus-visible{outline:2px solid #38bdf8;outline-offset:2px}' +
    '@media (max-width:480px){.tt-lang .tt-lang__btn{min-height:30px;padding:0 10px;font-size:12px}}' +
    // Japanese layouts often break lines anywhere; English words must stay whole.
    'html[lang="en"] body,html[lang="en"] body *{word-break:normal!important;line-break:auto!important}' +
    'html[lang="en"] body{overflow-wrap:break-word}' +
    '[data-i18n-missing]{outline:2px dashed #f97316!important;outline-offset:2px}' +
    '@media print{.tt-lang{display:none!important}}';

  function addStyle() {
    if (doc.getElementById('tt-lang-style')) return;
    var s = doc.createElement('style');
    s.id = 'tt-lang-style';
    s.textContent = STYLE;
    (doc.head || root).appendChild(s);
  }

  function mountSwitch() {
    if (doc.querySelector('.tt-lang')) { markSwitch(); return; }
    var box = doc.createElement('div');
    box.className = 'tt-lang';
    box.setAttribute('data-i18n-skip', '');
    box.setAttribute('translate', 'no');
    box.setAttribute('role', 'group');
    box.setAttribute('aria-label', '言語 / Language');
    box.innerHTML = '<button type="button" class="tt-lang__btn" data-lang="ja" lang="ja">日本語</button>' +
      '<button type="button" class="tt-lang__btn" data-lang="en" lang="en">English</button>';
    box.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-lang]') : null;
      if (!b) return;
      var lang = b.getAttribute('data-lang');
      // Some pages have their own English address; go there instead of translating in place.
      var own = lang === 'en' && current === 'ja' ? doc.querySelector('link[rel="alternate"][hreflang="en"]') : null;
      if (own) { remember('en'); location.href = new URL(own.href).pathname; return; }
      setLang(lang);
    });
    var slot = doc.querySelector('[data-lang-switch]');
    if (slot) { box.classList.add('tt-lang--inline'); slot.appendChild(box); } else doc.body.appendChild(box);
    markSwitch();
  }

  function onReady(fn) {
    if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', fn, { once: true });
    else fn();
  }

  addStyle();
  var wanted = initialLang();
  root.setAttribute('data-lang', 'ja');
  if (wanted === 'en') {
    root.classList.add('tt-i18n-wait');
    setTimeout(reveal, 2500);
    if (doc.querySelector('link[rel="canonical"]')) load();
  }
  onReady(function () {
    mountSwitch();
    if (wanted === 'en') setLang('en', false).then(reveal, reveal);
  });

  window.__ttI18n = {
    collect: collect,
    setLang: function (lang) { return setLang(lang); },
    lang: function () { return current; },
    pageKey: pageKey,
    norm: norm,
    missing: function () { return Object.keys(missing); }
  };
})();
