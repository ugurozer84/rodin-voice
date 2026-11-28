/* Maylo Watch – UI redesign · ortak prototip davranışı (düz JavaScript, bağımlılık yok)
   Bu dosya gerçek cihaz işlevi yazmaz: API, OAuth, Bluetooth veya ev cihazı çağrısı yoktur.
   Her kontrol window üzerinde "maylo:action" olayı üretir: detail = {screenId, actionId, value}.
   Bölümler: çekirdek · durum · dil · basma · gezinme · kaydırma · kabuk · saat ekranları · telefon sayfaları */
(function () {
  'use strict';
  var D = window.MAYLO_DATA || { tools: [], kb: {}, icons: {}, titles: {} };
  var EN = window.MAYLO_I18N_EN || {};
  var root = document.querySelector('[data-screen-id][data-surface]');
  if (!root) return;
  var isWatch = root.dataset.surface === 'watch';
  var qs = new URLSearchParams(location.search);
  var embed = qs.has('embed');
  if (embed) document.body.classList.add('embed');
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var has = function (list, s) { return (' ' + list + ' ').indexOf(' ' + s + ' ') >= 0; };
  var el = function (tag, cls, htmlText) { var e = document.createElement(tag); if (cls) e.className = cls; if (htmlText != null) e.innerHTML = htmlText; return e; };
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  var TAU = Math.PI * 2;
  var ws = isWatch ? $('.ws', root) : null;
  var lang = 'tr';
  var J = { /* yalnız JS'in ürettiği metinler: [tr, en] */
    face: ['Maylo yüzü', 'Maylo face'], nightclub: ['Disko modu', 'Disco mode'], showcase: ['Yüz animasyonu önizlemesi', 'Face animation preview'],
    scope: ['Yüz ve ifade animasyonları kapsam dışı; burada tasarlanmadı.', 'Faces and expression animations are out of scope and not designed here.'],
    tapBack: ['Dokun: geri dön', 'Tap: go back'], quick: ['Hızlı ayarlar', 'Quick settings'], micOn: ['Mikrofonu kapat', 'Turn mic off'], micOff: ['Mikrofonu aç', 'Turn mic on'],
    truths: [['Seni son zamanlarda en çok ne güldürdü?', 'What made you laugh the most lately?'], ['Bir süper gücün olsa hangisini seçerdin?', 'If you had one superpower, which would you pick?'],
      ['Çocukken büyüyünce ne olmak isterdin?', 'What did you want to be when you grew up?'], ['Gizli bir yeteneğin var mı?', 'Do you have a hidden talent?']],
    dares: [['Bir hayvanı taklit et, diğerleri tahmin etsin.', 'Imitate an animal and let the others guess.'], ['En komik sesinle herkese merhaba de.', 'Say hello to everyone in your funniest voice.'],
      ['Kendi süper kahraman pozunu göster.', 'Show your own superhero pose.'], ['On saniye boyunca yavaş çekimde hareket et.', 'Move in slow motion for ten seconds.']]
  };
  var j = function (k) { return J[k][lang === 'en' ? 1 : 0]; };

  /* ── tekrarlayan döngüler: ekran terk edilince / durum değişince durur ── */
  var intervals = [], rafs = [];
  function every(ms, fn) { if (embed) return 0; var id = setInterval(fn, ms); intervals.push(id); return id; }
  function frame(fn) { var id = requestAnimationFrame(fn); rafs.push(id); return id; }
  function stopLoops() { intervals.forEach(clearInterval); rafs.forEach(cancelAnimationFrame); intervals = []; rafs = []; }
  function animate(ms, ease, step, done) {
    var t0 = performance.now();
    (function tick(now) { var t = clamp((now - t0) / ms, 0, 1); step(ease(t), t); if (t < 1) frame(tick); else if (done) done(); })(t0);
  }
  var easeQuart = function (t) { var u = 1 - t; return 1 - u * u * u * u; };
  var easeCubic = function (t) { var u = 1 - t; return 1 - u * u * u; };
  var linear = function (t) { return t; };

  /* ── olay ── */
  function emit(target, value) {
    var sc = target.closest('[data-screen-id]') || root;
    var detail = { screenId: sc.dataset.screenId, actionId: target.dataset.actionId, value: value === undefined ? null : value };
    window.dispatchEvent(new CustomEvent('maylo:action', { detail: detail }));
    return detail;
  }
  var logEl = null;
  function log(text, cls) {
    if (!logEl) return;
    var li = el('li', cls || ''); li.textContent = text; logEl.insertBefore(li, logEl.firstChild);
    while (logEl.children.length > 12) logEl.removeChild(logEl.lastChild);
  }
  window.addEventListener('maylo:action', function (e) { log('maylo:action ' + JSON.stringify(e.detail)); });
  window.addEventListener('maylo:hardware', function (e) { log('maylo:hardware ' + JSON.stringify(e.detail), 'hwlog'); });

  /* ── durum (örnek state) ── */
  var hooks = [], chipBox = null;
  function state() { return root.dataset.state; }
  function setState(s) {
    stopLoops();
    root.dataset.state = s;
    $$('[data-show]').forEach(function (e) { e.toggleAttribute('hidden', !has(e.dataset.show, s)); });
    $$('[data-hide-in]').forEach(function (e) { e.toggleAttribute('hidden', has(e.dataset.hideIn, s)); });
    $$('[data-disabled-in]').forEach(function (e) { e.disabled = has(e.dataset.disabledIn, s); });
    $$('[data-class-in]').forEach(function (e) {
      e.dataset.classIn.split(';').forEach(function (rule) {
        var p = rule.split(':'); if (p.length < 2) return;
        p[1].split(' ').forEach(function (c) { if (c) e.classList.toggle(c, has(p[0], s)); });
      });
    });
    $$('[data-dim-in]').forEach(function (e) { e.style.opacity = has(e.dataset.dimIn, s) ? '.35' : ''; });
    $$('[data-live-in]').forEach(function (e) { e.classList.toggle('live', has(e.dataset.liveIn, s)); });
    $$('[data-values]').forEach(function (e) { var v = JSON.parse(e.dataset.values); e.value = v[s] !== undefined ? v[s] : ''; });
    $$('[data-unchecked-in]').forEach(function (e) { e.checked = !has(e.dataset.uncheckedIn, s); });
    $$('[data-off-in]').forEach(function (e) { if (has(e.dataset.offIn, s)) e.setAttribute('aria-pressed', 'false'); });
    $$('[data-toggle-state]').forEach(function (e) { e.setAttribute('aria-pressed', s === e.dataset.toggleState.split(' ')[0] ? 'true' : 'false'); });
    if (chipBox) $$('.chip', chipBox).forEach(function (c) { c.setAttribute('aria-pressed', c.dataset.state === s ? 'true' : 'false'); });
    hooks.forEach(function (h) { h(s); });
  }
  function stateChips() {
    var box = el('div', 'chips');
    JSON.parse(root.dataset.states || '[]').forEach(function (st) {
      var c = el('button', 'chip'); c.type = 'button'; c.textContent = st.label; c.dataset.state = st.id;
      c.setAttribute('aria-pressed', st.id === state() ? 'true' : 'false');
      c.addEventListener('click', function () { setState(st.id); });
      box.appendChild(c);
    });
    chipBox = box; return box;
  }

  /* ── dil: Türkçe varsayılan (HTML içinde); İngilizce sözlük isteğe bağlı ── */
  var trText = new WeakMap(), trAria = new WeakMap(), trPh = new WeakMap();
  function setLang(l) {
    lang = l; document.documentElement.lang = l;
    $$('[data-i18n]').forEach(function (e) {
      if (!trText.has(e)) trText.set(e, e.innerHTML);
      var k = e.dataset.i18n; e.innerHTML = (l === 'en' && EN[k]) ? EN[k] : trText.get(e);
    });
    $$('[data-i18n-aria]').forEach(function (e) {
      if (!trAria.has(e)) trAria.set(e, e.getAttribute('aria-label'));
      var k = e.dataset.i18nAria; e.setAttribute('aria-label', (l === 'en' && EN[k]) ? EN[k] : trAria.get(e));
    });
    $$('[data-i18n-ph]').forEach(function (e) {
      if (!trPh.has(e)) trPh.set(e, e.getAttribute('placeholder'));
      var k = e.dataset.i18nPh; e.setAttribute('placeholder', (l === 'en' && EN[k]) ? EN[k] : trPh.get(e));
    });
  }
  function langChip() {
    var c = el('button', 'chip'); c.type = 'button'; c.textContent = 'English'; c.setAttribute('aria-pressed', 'false');
    c.addEventListener('click', function () { setLang(lang === 'tr' ? 'en' : 'tr'); c.setAttribute('aria-pressed', lang === 'en' ? 'true' : 'false'); });
    return c;
  }

  /* ── basılı durum: 100 ms (styles.css .is-pressed) ── */
  var pressed = null, pressAt = 0, suppressClick = false;
  function releasePress(now) {
    if (!pressed) return; var e = pressed; pressed = null;
    var wait = now ? 0 : Math.max(0, 90 - (performance.now() - pressAt));
    setTimeout(function () { e.classList.remove('is-pressed'); }, wait);
  }
  document.addEventListener('pointerdown', function (e) {
    var t = e.target.closest('[data-action-id],.chip,.hw,[data-page],.dock>button');
    if (!t || t.disabled) return;
    releasePress(true); pressed = t; pressAt = performance.now(); t.classList.add('is-pressed');
  });
  ['pointerup', 'pointercancel'].forEach(function (n) { window.addEventListener(n, function () { releasePress(false); }); });

  /* ── tıklama → olay + gezinme ── */
  document.addEventListener('click', function (e) {
    if (suppressClick) { e.preventDefault(); e.stopPropagation(); return; }
    var t = e.target.closest('[data-action-id]');
    if (!t || t.disabled) return;
    if (t.matches('input,select,textarea')) return;           /* değer değişince bildirilir */
    if (t.dataset.toggleState) {                               /* iki durum arası anahtar */
      var pair = t.dataset.toggleState.split(' '), next = state() === pair[0] ? pair[1] : pair[0];
      setState(next); t.setAttribute('aria-pressed', next === pair[0] ? 'true' : 'false'); emit(t, next === pair[0]); return;
    }
    if (t.hasAttribute('data-manual')) return;                 /* ekran modülü kendi değerini bildirir */
    var value = null;
    if (t.hasAttribute('data-toggle')) { var on = t.getAttribute('aria-pressed') !== 'true'; t.setAttribute('aria-pressed', on ? 'true' : 'false'); value = on; }
    if (t.dataset.group) {
      $$('[data-group="' + t.dataset.group + '"]').forEach(function (b) { b.setAttribute('aria-pressed', b === t ? 'true' : 'false'); });
      value = t.dataset.value || null;
    }
    if (t.dataset.ui) value = t.dataset.ui;
    emit(t, value);
    if (t.dataset.setState) setState(t.dataset.setState);
    if (isWatch && t.dataset.nav) go(t.dataset.nav, t.dataset.dir || 'forward');
    if (!isWatch && t.dataset.page) goPage(t.dataset.page);
  });
  function fieldValue(t) { return t.type === 'password' ? null : t.type === 'checkbox' ? t.checked : t.value; }
  document.addEventListener('change', function (e) {
    var t = e.target.closest('input[data-action-id],select[data-action-id],textarea[data-action-id]');
    if (t) emit(t, fieldValue(t));
  });

  /* ── gezinme (saat): 90 ms çıkış + 220 ms giriş ── */
  var faceShown = null;
  function fileFor(target) {
    var p = target.split('?'), q = p[1] ? '?' + p[1] : '';
    if (embed) q += (q ? '&' : '?') + 'embed=1';
    return p[0] + '.html' + q;
  }
  function go(target, dir) {
    if (target === 'face') return showFace('face', dir);
    if (target.indexOf('mode:') === 0) return showFace(target.slice(5), 'forward');
    try { sessionStorage.setItem('maylo:enter', dir || 'forward'); } catch (err) { /* özel pencere */ }
    stopLoops();
    if (ws) ws.classList.add('leave-' + (dir || 'forward'));
    setTimeout(function () { location.href = fileFor(target); }, 90);
  }
  function showFace(kind, dir, existing) {
    if (faceShown) return;
    var f = existing || el('div', 'ws faceph');
    f.className = 'ws faceph' + (existing ? '' : ' enter-' + (dir === 'down' ? 'down' : 'forward'));
    f.innerHTML = '<b>' + j(kind) + '</b><span>' + j('scope') + '</span><span class="c-sun">' + j('tapBack') + '</span>';
    f.style.transform = ''; f.style.zIndex = 9;
    if (!existing) root.appendChild(f);
    faceShown = f;
    f.addEventListener('click', function (e) { e.stopPropagation(); f.remove(); faceShown = null; });
  }
  window.addEventListener('pageshow', function () { if (ws) ws.className = ws.className.replace(/\bleave-\w+/g, '').trim(); });
  function goPage(page) { location.href = 'web.' + page + '.html' + (embed ? '?embed=1' : ''); }

  /* ── kaydırma (saat): ekran parmakla birlikte hareket eder ── */
  function toolPeek(i) { return el('div', 'ws peek', D.tools[i].html); }
  function genericPeek(kind) {
    if (kind === 'face') { var f = el('div', 'ws faceph peek'); f.innerHTML = '<b>' + j('face') + '</b><span>' + j('scope') + '</span>'; return f; }
    return el('div', 'ws peek peek-generic', (D.icons.sliders || '') + '<span>' + j('quick') + '</span>');
  }
  function initSwipe() {
    var mode = root.dataset.swipe;
    if (mode === 'none') return;
    var start = null, axis = null, d = 0, vel = 0, lastT = 0, lastD = 0, busy = false, peeks = {};
    function cur() { return +root.dataset.toolIndex; }
    function peek(sign) {
      var key = axis + sign;
      if (peeks[key] !== undefined) return peeks[key];
      var p = null;
      if (axis === 'x') p = toolPeek((cur() + 13 + (sign < 0 ? 1 : -1)) % 13);
      else if (sign > 0) p = genericPeek('face');
      else if (root.dataset.screenId !== 'watch.21.quick-settings') p = genericPeek('quick');
      if (p) { p.style.transform = 'translate(999px,0)'; root.appendChild(p); if (lang === 'en') setLang('en'); }
      peeks[key] = p; return p;
    }
    function render() {
      var sign = d < 0 ? -1 : 1, p = d ? peek(sign) : null, shown = p ? d : d * 0.3;
      ws.style.transform = axis === 'x' ? 'translateX(' + shown + 'px)' : 'translateY(' + shown + 'px)';
      Object.keys(peeks).forEach(function (k) { if (peeks[k] && peeks[k] !== p) peeks[k].style.transform = 'translate(999px,0)'; });
      if (p) p.style.transform = axis === 'x' ? 'translateX(' + (d - sign * 468) + 'px)' : 'translateY(' + (d - sign * 468) + 'px)';
    }
    function cleanup(keep) {
      Object.keys(peeks).forEach(function (k) { if (peeks[k] && peeks[k] !== keep) peeks[k].remove(); });
      peeks = {}; ws.style.transform = ''; busy = false; axis = null; d = 0;
      setTimeout(function () { suppressClick = false; }, 60);
    }
    function settle(commit) {
      var sign = d < 0 ? -1 : 1, p = peek(sign);
      if (!p) commit = false;
      var from = d, to = commit ? sign * 468 : 0, ms = 120 + Math.abs(to - from) * 100 / 468, ax = axis;
      busy = true;
      animate(ms, easeCubic, function (k) { d = from + (to - from) * k; render(); }, function () {
        if (!commit) { cleanup(); return setState(state()); }
        if (ax === 'x') {
          var idx = (cur() + 13 + (sign < 0 ? 1 : -1)) % 13, tool = D.tools[idx];
          if (mode === 'carousel') {                         /* yerinde değişim: yeni kart mevcut ekran olur */
            ws.innerHTML = tool.html; root.dataset.screenId = tool.screenId; root.dataset.toolIndex = idx; root.dataset.title = D.titles[tool.screenId];
            try { history.replaceState(null, '', tool.screenId + '.html' + location.search); } catch (err) { /* file:// kısıtı */ }
            cleanup(); if (lang === 'en') setLang('en'); refreshPanel();
          } else { try { sessionStorage.setItem('maylo:enter', 'none'); } catch (err) { } location.href = fileFor(tool.screenId); }
        } else if (sign < 0) { try { sessionStorage.setItem('maylo:enter', 'none'); } catch (err) { } location.href = fileFor('watch.21.quick-settings'); }
        else { var f = p; cleanup(f); showFace('face', 'down', f); }
      });
    }
    root.addEventListener('pointerdown', function (e) {
      if (busy || faceShown || e.target.closest('[data-own-drag]')) return;
      start = { x: e.clientX, y: e.clientY }; axis = null; d = 0; vel = 0; lastT = performance.now(); lastD = 0;
    });
    window.addEventListener('pointermove', function (e) {
      if (!start) return;
      var k = 468 / root.getBoundingClientRect().width, dx = (e.clientX - start.x) * k, dy = (e.clientY - start.y) * k;
      if (!axis) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) < 10) return;
        var a = Math.abs(dx) >= Math.abs(dy) ? 'x' : 'y';
        if (mode === 'horizontal' && a === 'y') { start = null; return; }   /* dikey hareket metne ait */
        axis = a; releasePress(true); suppressClick = true; stopLoops();
      }
      d = clamp(axis === 'x' ? dx : dy, -468, 468);
      var now = performance.now(); if (now > lastT) { vel = (d - lastD) / (now - lastT); lastT = now; lastD = d; }
      render();
    });
    ['pointerup', 'pointercancel'].forEach(function (n) {
      window.addEventListener(n, function () {
        if (!start) return; start = null;
        if (!axis) return;
        settle(Math.abs(d) > 84 || (Math.abs(vel) > 0.6 && Math.abs(d) >= 42 && vel * d > 0));
      });
    });
  }

  /* ── prototip kabuğu ── */
  var panelTitle = null, panelCode = null, panelNav = null;
  function refreshPanel() {
    if (!panelTitle) return;
    var sid = root.dataset.screenId, order = D.order ? D.order[isWatch ? 'watch' : 'phone'] : [], i = order.indexOf(sid);
    panelTitle.textContent = root.dataset.title || D.titles[sid] || sid; panelCode.textContent = sid;
    document.title = panelTitle.textContent + ' · ' + sid + ' · Maylo Watch';
    if (i >= 0 && panelNav) {
      var prev = order[(i + order.length - 1) % order.length], next = order[(i + 1) % order.length];
      panelNav.innerHTML = '<a href="' + prev + '.html">‹ Önceki ekran</a><a href="../../index.html">Galeri</a><a href="' + next + '.html">Sonraki ekran ›</a>';
    }
  }
  function panelBody(box) {
    var head = el('div', 'sec'); panelTitle = el('h1'); panelCode = el('code'); head.appendChild(panelTitle); head.appendChild(el('div', '', '&nbsp;')); head.appendChild(panelCode); box.appendChild(head);
    var st = el('div', 'sec', '<h2>Örnek durumlar</h2>'); st.appendChild(stateChips()); box.appendChild(st);
    var opt = el('div', 'sec', '<h2>Görünüm</h2>'), chips = el('div', 'chips'); chips.appendChild(langChip());
    if (isWatch) {
      var safe = el('button', 'chip'); safe.type = 'button'; safe.textContent = 'Güvenli alan (r=210)'; safe.setAttribute('aria-pressed', 'false');
      safe.addEventListener('click', function () { var r = $('.safe-ring', root); if (r) { r.remove(); safe.setAttribute('aria-pressed', 'false'); } else { root.appendChild(el('span', 'safe-ring')); safe.setAttribute('aria-pressed', 'true'); } });
      chips.appendChild(safe);
    }
    opt.appendChild(chips); box.appendChild(opt);
    if (isWatch) {
      var pres = root.dataset.screenId === 'watch.03.presentation';
      box.appendChild(el('div', 'sec', '<h2>Fiziksel tuşlar</h2><ul class="hwlegend">' + (pres
        ? '<li><i style="background:#ffc24d"></i>Sarı: önceki slayt</li><li><i style="background:#4f8dff"></i>Mavi: sonraki slayt · basılı tut: çık</li>'
        : '<li><i style="background:#ffc24d"></i>Sarı çift tık: Araçlar</li><li><i style="background:#4f8dff"></i>Mavi basılı tut: bas-konuş</li>') + '</ul>'));
    }
    var lg = el('div', 'sec', '<h2>Olay günlüğü</h2>'); logEl = el('ul', 'log'); lg.appendChild(logEl); box.appendChild(lg);
    panelNav = el('div', 'pnav'); box.appendChild(panelNav);
    refreshPanel();
  }
  function hardware(bezel) {
    function hw(color) { var b = el('button', 'hw ' + color); b.type = 'button'; b.setAttribute('aria-label', color === 'yellow' ? 'Fiziksel sarı tuş' : 'Fiziksel mavi tuş'); bezel.appendChild(b); return b; }
    function fire(button, gesture) { window.dispatchEvent(new CustomEvent('maylo:hardware', { detail: { screenId: root.dataset.screenId, button: button, gesture: gesture } })); }
    var y = hw('yellow'), b = hw('blue'), pres = function () { return root.dataset.screenId === 'watch.03.presentation'; }, holdT = 0, held = false;
    y.addEventListener('click', function () { if (pres()) { fire('yellow', 'click'); var p = $('[data-action-id$=".previous-slide"]'); if (p) p.click(); } });
    y.addEventListener('dblclick', function () { if (!pres()) { fire('yellow', 'double-click'); go('watch.16.tool-' + (D.tools[+root.dataset.toolIndex] || D.tools[7]).screenId.split('tool-')[1], 'forward'); } });
    b.addEventListener('pointerdown', function () { held = false; holdT = setTimeout(function () { held = true; fire('blue', 'hold-start'); if (pres()) { var g = $('.cap.bottom'); if (g) g.click(); } }, 450); });
    b.addEventListener('pointerup', function () { clearTimeout(holdT); if (held) { if (!pres()) fire('blue', 'hold-end'); } else if (pres()) { fire('blue', 'click'); var n = $('[data-action-id$=".next-slide"]'); if (n) n.click(); } });
    b.addEventListener('pointerleave', function () { clearTimeout(holdT); });
  }
  function buildWatchShell() {
    var stage = el('div', 'stage'), bezel = el('div', 'bezel');
    root.parentNode.insertBefore(stage, root); bezel.appendChild(root); stage.appendChild(bezel);
    if (embed) return;
    hardware(bezel);
    var panel = el('aside', 'panel'); stage.parentNode.insertBefore(panel, stage.nextSibling); panelBody(panel);
    function fit() { var k = Math.min(1, (window.innerWidth - 24) / 566); stage.style.zoom = k < 1 ? k : ''; }
    fit(); window.addEventListener('resize', fit);
  }
  function buildPhoneDock() {
    if (embed) return;
    var dock = el('div', 'dock'), btn = el('button', '', 'Prototip'), sheet = el('div', 'sheet'); btn.type = 'button'; sheet.hidden = true;
    btn.addEventListener('click', function () { sheet.hidden = !sheet.hidden; });
    dock.appendChild(btn); dock.appendChild(sheet); document.body.appendChild(dock);
    sheet.className = 'sheet panel'; panelBody(sheet);
  }

  /* ════════ SAAT EKRANLARI ════════ */
  var RING_C = TAU * 203, RING_ARC = RING_C * 262 / 360;
  function setRing(field, p) { var r = $('[data-ring="' + field + '"]'); if (r) r.setAttribute('stroke-dasharray', (RING_ARC * clamp(p, 0, 1)).toFixed(1) + ' ' + RING_C.toFixed(1)); }
  function setDyn(field, text) { $$('[data-dyn="' + field + '"]').forEach(function (e) { e.textContent = text; }); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function parseClock(t) { return t.split(':').reduce(function (a, b) { return a * 60 + (+b); }, 0); }
  function onAct(suffix, fn) { $$('[data-action-id$=".' + suffix + '"]').forEach(function (b) { b.addEventListener('click', function (e) { if (!suppressClick && !b.disabled) fn(b, e); }); }); }
  var W = {};

  W['watch.09.sound'] = function () {
    var v = 76, slider = $('.slider');
    function set(n) { v = clamp(Math.round(n), 0, 100); setDyn('volume_percent', v); setRing('volume_percent', v / 100); $('.fill', slider).style.width = v + '%'; $('.knob', slider).style.left = v + '%'; slider.setAttribute('aria-valuenow', v); }
    $$('[data-step]').forEach(function (b) { b.addEventListener('click', function () { set(v + (+b.dataset.step)); emit(b, v); }); });
    function fromEvent(e) { var r = slider.getBoundingClientRect(); set((e.clientX - r.left) / r.width * 100); }
    slider.setAttribute('data-own-drag', '');
    slider.addEventListener('pointerdown', function (e) { slider.setPointerCapture(e.pointerId); slider.dragging = true; fromEvent(e); });
    slider.addEventListener('pointermove', function (e) { if (slider.dragging) fromEvent(e); });
    slider.addEventListener('pointerup', function () { if (slider.dragging) { slider.dragging = false; emit(slider, v); } });
    slider.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { set(v + (e.key === 'ArrowRight' ? 5 : -5)); emit(slider, v); } });
    hooks.push(function (s) { if (s === 'min') set(0); else if (s === 'max') set(100); else if (s === 'default') set(76); });
  };
  W['watch.32.brightness'] = function () {
    var v = 70;
    function set(n) { v = clamp(Math.round(n), 4, 100); setDyn('brightness_percent', v); setRing('brightness_percent', v / 100); }
    $$('[data-step]').forEach(function (b) { b.addEventListener('click', function () { set(v + (+b.dataset.step)); emit(b, v); }); });
    hooks.push(function (s) { set(s === 'min' ? 4 : s === 'max' ? 100 : 70); });
  };
  W['watch.03.presentation'] = function () {
    var slide = 3, total = 24;
    function move(b, n) { if (state() === 'connected') { slide = clamp(slide + n, 1, total); setDyn('slide', slide); } emit(b, n); }
    onAct('previous-slide', function (b) { move(b, -1); }); onAct('next-slide', function (b) { move(b, 1); });
  };
  W['watch.05.wifi-scan'] = function () {
    onAct('yenile.4', function () { setState('scanning'); setTimeout(function () { if (state() === 'scanning') setState('found'); }, 900); });
    onAct('sonraki.5', function () { setState('last-page'); }); onAct('onceki.3', function () { setState('found'); });
  };
  W['watch.10.meeting'] = function () {
    onAct('kaydi-baslat.0', function (b) { emit(b, null); setState('recording'); });
    onAct('ara-ver', function (b) { var p = state() === 'recording'; emit(b, p ? 'pause' : 'resume'); setState(p ? 'paused' : 'recording'); });
    onAct('bitir', function (b) { emit(b, null); setState('finishing'); });
    hooks.push(function (s) {
      if (s !== 'recording') return;
      var span = $$('[data-dyn="elapsed_seconds"]').filter(function (e) { return !e.closest('[hidden]'); })[0]; if (!span) return;
      var t = parseClock(span.textContent);
      every(1000, function () { t++; span.textContent = pad(Math.floor(t / 3600)) + ':' + pad(Math.floor(t / 60) % 60) + ':' + pad(t % 60); });
    });
  };
  W['watch.15.bluetooth'] = function () {
    onAct('yeni-cihaz-eslestir.0', function (b) { var p = state() === 'pairing'; emit(b, p ? 'stop-pairing' : 'pair'); setState(p ? 'ready' : 'pairing'); });
    onAct('bluetoothu-kapat.1', function (b) { emit(b, null); setState('off'); });
  };
  W['watch.18.alarm-settings'] = function () {
    var h = 7, m = 30, days = 'on';
    $$('[data-field]').forEach(function (b) {
      b.addEventListener('click', function () {
        if (b.dataset.field === 'hour') h = (h + 24 + (+b.dataset.step)) % 24; else m = (m + 60 + (+b.dataset.step)) % 60;
        setDyn('alarm_hour', pad(h)); setDyn('alarm_minute', pad(m)); emit(b, pad(h) + ':' + pad(m));
      });
    });
    var en = $('[data-action-id$=".alarm-acik.4"]');
    onAct('alarm-acik.4', function (b) { var on = state() === 'off'; emit(b, on); setState(on ? days : 'off'); });
    onAct('her-gun.5', function (b) { days = days === 'on' ? 'weekdays' : 'on'; emit(b, days === 'on' ? 'every-day' : 'weekdays'); if (state() !== 'off') setState(days); });
    hooks.push(function (s) { en.setAttribute('aria-pressed', s === 'off' ? 'false' : 'true'); if (s !== 'off') days = s; });
  };
  W['watch.21.quick-settings'] = function () {
    var levels = [12, 39, 71, 100], li = 2;
    onAct('mik-ac.0', function (b) { var on = state() !== 'mic-on'; emit(b, on); setState(on ? 'mic-on' : 'mic-off'); });
    onAct('parlaklik.1', function (b) { li = (li + 1) % 4; setDyn('brightness_percent', levels[li]); emit(b, levels[li]); });
  };
  W['watch.22.decision-wheel'] = function () {
    var arrow = $('[data-arrow]'), a = -38 * Math.PI / 180, spinning = false, btn = $('[data-action-id$=".spin"]');
    function draw() { arrow.setAttribute('transform', 'rotate(' + (a * 180 / Math.PI).toFixed(2) + ' 234 234)'); }
    function norm(r) { var n = r % TAU; return n < 0 ? n + TAU : n; }
    function spin() {
      stopLoops(); spinning = true; ws.removeAttribute('data-result');
      root.dataset.state = 'spinning'; setStateQuiet('spinning');
      var start = norm(a), target; do { target = Math.random() * TAU; } while (Math.abs(Math.cos(target)) < 0.14);   /* dikey sınırın ±8° yakınına düşmez */
      var finish = start + TAU * 5 + norm(target - start);
      animate(3300, easeQuart, function (k) { a = start + (finish - start) * k; draw(); }, function () {
        a = target; draw(); spinning = false;
        var yes = Math.cos(a) > 0;                                  /* ok ile sonuç aynı açıdan */
        setStateQuiet(yes ? 'yes' : 'no'); ws.dataset.result = yes ? 'yes' : 'no';
      });
    }
    function setStateQuiet(s) { quiet = true; setState(s); quiet = false; }
    var quiet = false;
    btn.addEventListener('click', function () { if (suppressClick) return; emit(btn, null); spin(); });
    hooks.push(function (s) {
      if (quiet) return;
      if (s === 'spinning') return spin();
      a = (s === 'yes' ? -38 : 218) * Math.PI / 180; draw(); ws.dataset.result = s;
    });
    if (qs.has('auto')) setTimeout(spin, 260);
  };
  W['watch.23.truth-dare'] = function () {
    var deg = -30, last = null, quiet = false, prevQ = { truth: -1, dare: -1 };
    function bottle() { return $('[data-bottle]'); }
    function draw() { var b = bottle(); if (b) b.setAttribute('transform', 'rotate(' + deg.toFixed(2) + ' 234 192)'); }
    function dots(lit) { $$('[data-dotn]').forEach(function (c) { var on = +c.dataset.dotn === lit; c.setAttribute('fill', on ? '#ffc24d' : '#5b5675'); c.setAttribute('r', on ? 9 : 5); }); }
    function q(s) { quiet = true; setState(s); quiet = false; }
    function spin(kind) {
      last = kind; q('spinning'); dots(-1);
      var start = ((deg % 360) + 360) % 360, k = Math.floor(Math.random() * 12), target = k * 30, finish = start + 1800 + ((target - start) % 360 + 360) % 360;
      animate(3300, easeQuart, function (t) { deg = start + (finish - start) * t; draw(); }, function () {
        deg = target; draw(); dots(k);                              /* şişe ucu k. noktayı gösterir */
        animate(650, linear, function () { }, function () {
          var list = J[kind === 'dare' ? 'dares' : 'truths'], i = Math.floor(Math.random() * (list.length - 1)); if (i >= prevQ[kind] && prevQ[kind] >= 0) i++; prevQ[kind] = i;
          q(kind);
          var span = $$('[data-dyn="question"]').filter(function (e) { return !e.closest('[hidden]'); })[0]; if (span) span.textContent = list[i][lang === 'en' ? 1 : 0];
          var card = $('[data-qcard]');
          animate(240, easeCubic, function (e) { card.style.opacity = e; card.style.transform = 'translateY(' + (16 * (1 - e)) + 'px)'; }, function () { card.style.opacity = ''; card.style.transform = ''; });
        });
      });
    }
    $$('[data-kind]').forEach(function (b) { b.addEventListener('click', function () { emit(b, null); spin(b.dataset.kind); }); });
    onAct('spin-bottle', function (b) {
      emit(b, null);
      if (last) return spin(last);
      $$('[data-kind]').forEach(function (k) { k.classList.add('is-pressed'); setTimeout(function () { k.classList.remove('is-pressed'); }, 220); });
    });
    hooks.push(function (s) { if (quiet) return; if (s === 'spinning') return spin(last || 'truth'); if (s === 'idle') { deg = -30; draw(); dots(-1); } });
  };
  W['watch.24.podcast'] = function () {
    onAct('oynat.0', function (b) { var s = state(), next = (s === 'playing' || s === 'long') ? 'paused' : 'playing'; emit(b, next === 'paused' ? 'pause' : s === 'paused' ? 'resume' : 'play'); setState(next); });
    onAct('durdur.1', function (b) { emit(b, null); setState('ready'); });
    hooks.push(function (s) {
      if (s !== 'playing' && s !== 'long') return;
      var span = $$('[data-dyn="seconds"]').filter(function (e) { return !e.closest('[hidden]'); })[0]; if (!span) return;
      var t = parseClock(span.textContent);
      every(1000, function () { t++; span.textContent = pad(Math.floor(t / 60)) + ':' + pad(t % 60); });
    });
  };
  W['watch.25.claude-reader'] = function () {
    var box = $('[data-reader]'), body = box ? $('.body', box) : null, y = 0, bar = $('[data-scrollbar]');
    function max() { return Math.max(0, body.scrollHeight - 194); }
    function apply() {
      y = clamp(y, 0, max()); body.style.transform = 'translateY(' + (-y) + 'px)';
      var lines = Math.max(1, Math.round(body.scrollHeight / 28)), first = Math.round(y / 28) + 1;
      setDyn('scroll_offset', first + '–' + Math.min(lines, first + 6) + ' / ' + lines);
      if (bar) {
        var span = 24.4, thumb = Math.max(5, span * 194 / body.scrollHeight), a0 = -12.2 + (max() ? y / max() : 0) * (span - thumb), a1 = a0 + thumb;
        var p = function (a) { var r = a * Math.PI / 180; return (234 + 208 * Math.cos(r)).toFixed(1) + ' ' + (234 + 208 * Math.sin(r)).toFixed(1); };
        bar.setAttribute('d', 'M' + p(a0) + 'A208 208 0 0 1 ' + p(a1));
      }
    }
    if (box) {
      var sy = null, y0 = 0, v = 0, lt = 0, ly = 0, moved = false;
      box.addEventListener('pointerdown', function (e) { stopLoops(); sy = e.clientY; y0 = y; v = 0; lt = performance.now(); ly = y; moved = false; });
      window.addEventListener('pointermove', function (e) {
        if (sy === null) return;
        var k = 468 / root.getBoundingClientRect().width, dy = (e.clientY - sy) * k;
        if (!moved && Math.abs(dy) < 10) return; moved = true;
        y = y0 - dy; apply(); var now = performance.now(); if (now > lt) { v = (y - ly) / (now - lt); lt = now; ly = y; }
      });
      window.addEventListener('pointerup', function () {
        if (sy === null) return; sy = null; if (!moved) return;
        var from = y, to = clamp(y + v * 160, 0, max());             /* atalet */
        animate(300, easeCubic, function (k) { y = from + (to - from) * k; apply(); });
      });
      box.addEventListener('wheel', function (e) { y += e.deltaY; apply(); e.preventDefault(); }, { passive: false });
    }
    onAct('dictation-toggle', function (b) {
      var s = state();
      if (s === 'muted') return emit(b, 'muted');
      if (s === 'recording') { emit(b, 'finish-and-send'); return setState('uploading'); }
      if (s === 'uploading' || s === 'transcribing' || s === 'sending') return emit(b, null);
      emit(b, 'start'); setState('recording');
    });
    hooks.push(function (s) {
      if (body && (s === 'reply' || s === 'error')) apply();
      if (s === 'recording') { var n = 0; setDyn('recorded_seconds', n); every(1000, function () { setDyn('recorded_seconds', ++n); }); }
    });
  };
  W['watch.27.performance'] = function () {
    var N = 40, motion = [], sound = [], t = 0;
    for (var i = 0; i < N; i++) { motion.push(0.3 + 0.25 * Math.sin(i / 3)); sound.push(0.2 + 0.15 * Math.cos(i / 4)); }
    function pts(arr) { return arr.map(function (v, i2) { return (i2 * 332 / (N - 1)).toFixed(0) + ',' + (100 - clamp(v, 0, 1) * 90).toFixed(0); }).join(' '); }
    function draw() { $('[data-line="motion"]').setAttribute('points', pts(motion)); $('[data-line="sound"]').setAttribute('points', pts(sound)); }
    onAct('baslat.0', function (b) { var on = state() === 'active' || state() === 'rhythm'; emit(b, on ? 'finish' : 'start'); if (!on) t = 0; setState(on ? 'finished' : 'active'); });
    hooks.push(function (s) {
      if (s !== 'active' && s !== 'rhythm') return;
      var span = $$('[data-dyn="elapsed_seconds"]').filter(function (e) { return !e.closest('[hidden]'); })[0];
      if (span) t = parseClock(span.textContent);
      var n = 0;
      every(200, function () {
        motion.shift(); sound.shift();
        motion.push(clamp(motion[N - 2] + (Math.random() - 0.5) * 0.3, 0.05, 0.95)); sound.push(clamp(sound[N - 2] + (Math.random() - 0.5) * 0.22, 0.05, 0.8)); draw();
        if (++n % 5 === 0 && span) { t++; span.textContent = Math.floor(t / 60) + ':' + pad(t % 60); }
      });
    });
  };
  W['watch.28.dice'] = function () {
    var box = $('[data-dice]'), count = 1, v1 = 5, v2 = 2, total = $('[data-total]');
    var PIPS = { 1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]], 4: [[-1, -1], [1, -1], [-1, 1], [1, 1]], 5: [[-1, -1], [1, -1], [0, 0], [-1, 1], [1, 1]], 6: [[-1, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [1, 1]] };
    function face(d, v) { if (+d.dataset.value === v && d.children.length) return; d.dataset.value = v; d.innerHTML = PIPS[v].map(function (p) { return '<i style="left:' + (50 + p[0] * 27 - 6.5) + '%;top:' + (50 + p[1] * 27 - 6.5) + '%;width:13%;height:13%"></i>'; }).join(''); }
    function build() {
      var spec = count === 1 ? [[234, 200, 170]] : [[164, 200, 124], [304, 200, 124]];
      box.innerHTML = spec.map(function (s, i) { return '<div class="die" data-die="' + (i + 1) + '" style="left:' + (s[0] - s[2] / 2) + 'px;top:' + (s[1] - s[2] / 2) + 'px;width:' + s[2] + 'px;height:' + s[2] + 'px;border-radius:' + Math.round(s[2] * 0.17) + 'px"></div>'; }).join('');
    }
    function show(a, b, rot) { var d = $$('.die', box); face(d[0], a); d[0].style.transform = 'rotate(' + rot + 'deg)'; if (d[1]) { face(d[1], b); d[1].style.transform = 'rotate(' + (-rot) + 'deg)'; } }
    function roll() {
      stopLoops(); total.hidden = true;
      v1 = 1 + Math.floor(Math.random() * 6); v2 = 1 + Math.floor(Math.random() * 6);
      $$('.die', box).forEach(function (d) { d.classList.remove('settle'); });
      var t0 = performance.now();
      animate(1300, linear, function () { var age = performance.now() - t0; show(1 + Math.floor(age / 85) % 6, 1 + (Math.floor(age / 75) + 3) % 6, Math.sin(age * 0.02) * 9); }, function () {
        show(v1, v2, 0);                                            /* görünen yüz = bildirilen değer */
        $$('.die', box).forEach(function (d) { d.classList.add('settle'); });
        if (count === 2) { setDyn('total', v1 + v2); total.hidden = false; }
      });
    }
    function setCount(n) { count = n; $$('[data-count]').forEach(function (b) { b.setAttribute('aria-pressed', +b.dataset.count === n ? 'true' : 'false'); }); build(); show(v1, v2, 0); }
    $$('[data-count]').forEach(function (b) { b.addEventListener('click', function () { emit(b, +b.dataset.count); quiet = true; setState(+b.dataset.count === 2 ? 'two' : 'one'); quiet = false; setCount(+b.dataset.count); roll(); }); });
    onAct('roll', function (b) { emit(b, null); roll(); });
    var quiet = false;
    hooks.push(function (s) {
      if (quiet) return;
      if (s === 'rolling') return roll();
      setCount(s === 'two' ? 2 : 1); total.hidden = count !== 2; if (count === 2) setDyn('total', v1 + v2);
    });
    if (qs.has('auto')) setTimeout(roll, 260);
  };
  W['watch.29.level'] = function () {
    var bubble = $('[data-bubble]'), tx = 0.24, ty = -0.14, x = tx, y = ty, hover = false, forced = null, quiet = false, t0 = performance.now();
    function draw() {
      bubble.style.transform = 'translate(' + clamp(x * 160, -115, 115).toFixed(1) + 'px,' + clamp(y * 160, -115, 115).toFixed(1) + 'px)';
      var flat = Math.abs(x) < 0.04 && Math.abs(y) < 0.04; bubble.style.background = flat ? '#35d39a' : '#ffc24d';
      var z = Math.sqrt(Math.max(0.01, 1 - x * x - y * y));
      setDyn('tilt_x', (Math.atan2(x, z) * 57.2958).toFixed(1)); setDyn('tilt_y', (Math.atan2(y, z) * 57.2958).toFixed(1));
      var want = flat ? 'flat' : 'tilted'; if (state() !== want) { quiet = true; var keep = intervals, keepR = rafs; intervals = []; rafs = []; setState(want); intervals = keep; rafs = keepR; quiet = false; }
    }
    root.addEventListener('pointermove', function (e) {
      if (e.pointerType === 'touch' || e.buttons) return;
      var r = root.getBoundingClientRect(); hover = true; forced = null; tx = clamp((e.clientX - r.left) / r.width - 0.5, -0.5, 0.5) * 1.3; ty = clamp((e.clientY - r.top) / r.height - 0.47, -0.5, 0.5) * 1.3;
    });
    root.addEventListener('pointerleave', function () { hover = false; });
    function run() {
      every(40, function () {
        if (forced) { tx = forced[0]; ty = forced[1]; }
        else if (!hover) { var t = (performance.now() - t0) / 1000; tx = 0.22 * Math.sin(t * 0.7); ty = 0.16 * Math.sin(t * 0.45 + 1); }
        x += (tx - x) * 0.4; y += (ty - y) * 0.4; draw();           /* ~80 ms yumuşatma */
      });
    }
    hooks.push(function (s) { if (quiet) return; forced = s === 'flat' ? [0, 0] : null; if (s === 'flat') { x = 0; y = 0; } else if (Math.abs(x) < 0.04) { x = 0.24; y = -0.14; } draw(); run(); });
  };
  /* klavye: tuş → alan; düzen tuşu ızgarayı yerinde değiştirir */
  function keyboard() {
    var field = $('.field'), fv = $('.fv', field), isPw = field.dataset.field === 'password', maxLen = isPw ? 63 : 32, value = null, kb = $('.kb');
    var samples = { filled: isPw ? 'ornek1' : 'Örnek Ağ', empty: '', long: isPw ? 'ornekuzunsifre123456' : 'Çok Uzun Adlı Örnek Kablosuz Ağ', limit: isPw ? new Array(64).join('x') : 'Otuz iki baytlık en uzun ağ adı!' };
    function draw() {
      var shown = isPw ? value.replace(/[\s\S]/g, '•') : value;
      if (shown.length > 20) shown = '…' + shown.slice(-19);
      fv.textContent = shown; field.classList.toggle('err', value.length >= maxLen);
    }
    function type(ch) { if (value.length + ch.length <= maxLen) { value += ch; draw(); } }
    kb.addEventListener('pointerdown', function (e) {
      var k = e.target.closest('.key'); if (!k) return;
      var pop = el('span', 'keypop'); pop.textContent = k.textContent; pop.style.left = (parseFloat(k.style.left) + parseFloat(k.style.width) / 2) + 'px'; pop.style.top = (parseFloat(k.style.top) - 66) + 'px';
      ws.appendChild(pop);
      var off = function () { pop.remove(); window.removeEventListener('pointerup', off); window.removeEventListener('pointercancel', off); };
      window.addEventListener('pointerup', off); window.addEventListener('pointercancel', off);
    });
    kb.addEventListener('click', function (e) {
      var k = e.target.closest('[data-ch],[data-kb]'); if (!k || suppressClick) return;
      if (k.dataset.ch !== undefined) { emit(k, isPw ? null : k.dataset.ch); return type(k.dataset.ch); }
      if (k.dataset.kb === 'space') { emit(k, isPw ? null : ' '); return type(' '); }
      if (k.dataset.kb === 'delete') { emit(k, null); value = Array.from(value).slice(0, -1).join(''); return draw(); }
      if (k.dataset.kb === 'layout') {
        var next = k.dataset.next, def = D.kb[next]; emit(k, next);
        var sid = def.screenIds[isPw ? 'password' : 'ssid'];
        kb.innerHTML = def.html.split('{SID}').join(sid); field.dataset.layout = next;
        root.dataset.screenId = sid; root.dataset.title = D.titles[sid]; refreshPanel(); if (lang === 'en') setLang('en');
      }
    });
    hooks.push(function (s) { value = samples[s] || ''; draw(); });
  }
  ['ssid', 'password', 'uppercase', 'symbols', 'turkish'].forEach(function (v) { W['watch.08.wifi-keyboard-' + v] = keyboard; });

  /* ════════ TELEFON / WEB SAYFALARI ════════ */
  var P = {};
  function phoneCommon() {
    var open = function (on) { document.body.classList.toggle('drawer-open', on); };
    var mt = $('#menuToggle'), cm = $('#closeMenu'), sc = $('[data-scrim]');
    var drawerScreen = root.dataset.screenId === 'web.navigation-drawer';
    if (mt) mt.addEventListener('click', function () { if (drawerScreen) setState('open'); else open(true); });
    [cm, sc].forEach(function (b) { if (b) b.addEventListener('click', function () { if (drawerScreen) setState('closed'); else open(false); }); });
    if (drawerScreen) hooks.push(function (s) { open(s === 'open'); });
    $$('#nav [data-page],.bottomnav [data-page]').forEach(function (b) { b.addEventListener('click', function () { /* genel tıklama işleyicisi yönlendirir */ }); });
    $$('input[data-output]').forEach(function (r) {
      var out = document.getElementById(r.dataset.output), scale = +r.dataset.outputScale || 0;
      var upd = function () { out.textContent = scale ? Math.round(r.value * 100 / scale) : r.value; };
      r.addEventListener('input', upd); upd();
    });
    $$('select[data-select-state]').forEach(function (s) { s.addEventListener('change', function () { setState(s.value); }); hooks.push(function (st) { if (has(s.dataset.selectState, st)) s.value = st; }); });
  }
  P['web.home'] = function () {
    var m = $('#mute');
    m.addEventListener('click', function () { var on = m.getAttribute('aria-pressed') !== 'true'; setTimeout(function () { m.innerHTML = (on ? D.icons.mic + j('micOn') : D.icons['mic-off'] + j('micOff')); }, 0); });
  };
  P['web.marquee'] = function () {
    var ta = $('#marqueeText'), prev = $('#wordPreview'), dur = $('#wordDuration'), mode = $('#messageMode'), colors = ['#ffc24d', '#35d39a', '#bfa2ff', '#8fb6ff', '#ff9a9a'], i = 0, timer = 0;
    function words() { var t = (ta.value || ta.getAttribute('placeholder') || '').trim().split(/\s+/).filter(Boolean); return t.length ? t.slice(0, 60) : ['Merhaba!']; }
    function tick() { var w = words(); prev.textContent = w[i % w.length]; prev.style.color = colors[i % colors.length]; i++; }
    function run() { clearInterval(timer); if (embed || state() === 'paused' || document.hidden) return; timer = setInterval(tick, +dur.value); }
    dur.addEventListener('change', run); ta.addEventListener('input', function () { i = 0; });
    mode.addEventListener('change', function () { setState(mode.value === 'scroll' ? 'scroll' : (ta.value ? 'filled' : 'empty')); });
    document.addEventListener('visibilitychange', run);
    hooks.push(function (s) { mode.value = s === 'scroll' ? 'scroll' : 'words'; i = 0; tick(); run(); });
  };
  P['web.clock'] = function () {
    var days = $$('#alarmDays .day');
    function setDays(fn) { days.forEach(function (d, i) { d.setAttribute('aria-pressed', fn(i) ? 'true' : 'false'); }); }
    $('#allDays').addEventListener('click', function () { setDays(function () { return true; }); });
    $('#weekDays').addEventListener('click', function () { setDays(function (i) { return i >= 1 && i <= 5; }); });
    $('#alarmEnabled').addEventListener('change', function (e) { setState(e.target.checked ? 'alarm-on' : 'alarm-off'); });
  };
  P['web.podcast'] = function () {
    $('#podcastExample').addEventListener('click', function () { setState('filled'); $('#podcastTitle').value = 'In Our Time'; });
  };
  P['web.companion'] = function () {
    var box = $('#companionReply');
    $('#companionUp').addEventListener('click', function () { box.scrollBy({ top: -84, behavior: 'smooth' }); });
    $('#companionDown').addEventListener('click', function () { box.scrollBy({ top: 84, behavior: 'smooth' }); });
    $('#companionMic').addEventListener('click', function () { var s = state(); if (s === 'listening') setState('sending'); else if (s === 'reply' || s === 'connected-empty') setState('listening'); });
  };
  P['web.performance'] = function () {
    var r = $('#performanceCursor'), line = $('[data-cursor]');
    r.addEventListener('input', function () {
      var x = 40 + (+r.value) / (+r.max) * 580; line.setAttribute('x1', x); line.setAttribute('x2', x);
      var first = $('#performancePoint'); first.firstChild.textContent = Math.floor(r.value / 60) + ':' + pad(r.value % 60) + ' · ';
    });
  };
  P['web.wifi'] = function () { $('#scanWifi').addEventListener('click', function () { setState('scanning'); setTimeout(function () { if (state() === 'scanning') setState('found'); }, 900); }); };

  /* ════════ başlat ════════ */
  if (isWatch) { buildWatchShell(); initSwipe(); } else { buildPhoneDock(); phoneCommon(); }
  var mod = (isWatch ? W : P)[root.dataset.screenId];
  if (mod) mod();
  var wanted = qs.get('state'), known = JSON.parse(root.dataset.states || '[]').map(function (s) { return s.id; });
  setState(known.indexOf(wanted) >= 0 ? wanted : root.dataset.state);
  if (isWatch) {
    var enter = null; try { enter = sessionStorage.getItem('maylo:enter'); sessionStorage.removeItem('maylo:enter'); } catch (err) { }
    if (enter && enter !== 'none' && !embed) ws.classList.add('enter-' + enter);
  }
  function pause(on) { root.classList.toggle('paused', on); if (on) stopLoops(); else setState(state()); }
  document.addEventListener('visibilitychange', function () { pause(document.hidden); });
  window.addEventListener('pagehide', function () { stopLoops(); root.classList.add('paused'); });
  window.Maylo = { setState: setState, setLang: setLang, emit: emit };
})();
