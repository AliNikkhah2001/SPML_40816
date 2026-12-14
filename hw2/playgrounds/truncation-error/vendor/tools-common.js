/* tools-common.js — NovaSolver Tool Pages Common Helpers */

/* ---- Embed mode (?embed=1) ----------------------------------------------
 * Renders only the simulator (params + viz). Header, hero, article, footer,
 * share box and injected chrome are hidden via .ns-embed CSS; ad requests are
 * paused (hidden ad slots must not fire impressions); the sidebar/support
 * injector checks window.NS_EMBED and skips itself. A small attribution link
 * back to the full page is appended — that backlink is the point of embeds. */
(function () {
  if (!/[?&]embed=1(&|$)/.test(window.location.search)) return;
  window.NS_EMBED = 1;
  document.documentElement.className += ' ns-embed';
  (window.adsbygoogle = window.adsbygoogle || []).pauseAdRequests = 1;
  var addBar = function () {
    if (document.getElementById('ns-embed-attr')) return;
    var canonical = document.querySelector('link[rel="canonical"]');
    var url = canonical ? canonical.href : window.location.href.split('?')[0];
    var a = document.createElement('a');
    a.id = 'ns-embed-attr';
    a.href = url;
    a.target = '_blank';
    a.rel = 'noopener';
    a.innerHTML = '⚡ NovaSolver';
    a.title = 'Open the full simulator';
    document.body.appendChild(a);
  };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', addBar);
  } else { addBar(); }
})();

/* Normalize legacy assignments such as input.value = "5.0 MPa" on number inputs. */
(function () {
  if (window.__novaNumberValueSanitizer) return;
  window.__novaNumberValueSanitizer = true;
  var desc = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
  if (!desc || !desc.get || !desc.set) return;
  Object.defineProperty(HTMLInputElement.prototype, 'value', {
    configurable: true,
    enumerable: desc.enumerable,
    get: function () {
      return desc.get.call(this);
    },
    set: function (value) {
      if (this.type === 'number' && typeof value === 'string') {
        var raw = value.trim();
        if (raw && !Number.isFinite(Number(raw))) {
          var match = raw.replace(/,/g, '').match(/^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?/i);
          if (match) return desc.set.call(this, match[0]);
        }
      }
      return desc.set.call(this, value);
    }
  });
})();

(function () {
  if (window.__novaChartLifecycleGuard) return;
  window.__novaChartLifecycleGuard = true;
  function installChartLifecycleGuard() {
    try {
      if (!window.Chart || !window.Chart.prototype || window.Chart.prototype.__novaLifecycleGuard) return;
      var proto = window.Chart.prototype;
      var originalDestroy = proto.destroy;
      var originalUpdate = proto.update;
      var originalResize = proto.resize;
      proto.__novaLifecycleGuard = true;
      proto.destroy = function () {
        this.__novaDestroyed = true;
        return originalDestroy ? originalDestroy.apply(this, arguments) : undefined;
      };
      proto.update = function () {
        if (this.__novaDestroyed || !this.canvas || !this.ctx) return;
        try {
          return originalUpdate ? originalUpdate.apply(this, arguments) : undefined;
        } catch (e) {
          if (e && /addEventListener|parentNode|fullSize/.test(String(e.message || e))) return;
          throw e;
        }
      };
      proto.resize = function () {
        if (this.__novaDestroyed || !this.canvas || !this.ctx) return;
        try {
          return originalResize ? originalResize.apply(this, arguments) : undefined;
        } catch (e) {
          if (e && /addEventListener|parentNode|fullSize/.test(String(e.message || e))) return;
          throw e;
        }
      };
    } catch (e) {}
  }
  installChartLifecycleGuard();
  document.addEventListener('DOMContentLoaded', installChartLifecycleGuard, { once: true });
})();

function hideDuplicateNumberInputs() {
  var groups = document.querySelectorAll('.param-group,.ctrl-group,.field,.slider-group,.control-group');
  Array.prototype.forEach.call(groups, function (group) {
    if (!group.querySelector('input[type="range"]')) return;
    var nums = Array.prototype.filter.call(group.querySelectorAll('input[type="number"]'), function (input) {
      return !input.disabled && input.type === 'number';
    });
    if (nums.length < 2) return;
    var preferred = group.querySelector('.num-wrap input[type="number"]') || nums[0];
    nums.forEach(function (input) {
      if (input !== preferred) input.classList.add('ux-hidden-duplicate-num');
    });
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', hideDuplicateNumberInputs);
} else {
  hideDuplicateNumberInputs();
}

/* === Slider ↔ Number Input Sync === */
/* Keep a number field editable while the range model is recomputed.
 * Range input events may synchronously call both syncToNum and updateSlider.
 * Commit on blur; incomplete/empty numeric input leaves the last model value.
 * Only syncFromNum-initiated editing is protected, not arbitrary focused inputs.
 */
function novaNumberIsEditing(el) {
  return !!(el && el.__novaNumberEditing);
}

function syncToNum(slId, numId) {
  var sl = document.getElementById(slId);
  var e = document.getElementById(numId);
  if (!sl || !e || novaNumberIsEditing(e) || (document.activeElement === e && !e.__novaNumberCommitting)) return;
  var scale = parseFloat(e.dataset.scale || e.dataset.sliderScale || sl.dataset.numScale || '1');
  if (!isFinite(scale) || scale === 0) scale = 1;
  var value = sl.value;
  if (scale !== 1) {
    var scaled = parseFloat(sl.value) * scale;
    if (isFinite(scaled)) {
      var decimals = e.dataset.decimals;
      value = decimals !== undefined ? scaled.toFixed(parseInt(decimals, 10)) : String(+scaled.toFixed(12));
    }
  }
  if (e.tagName === 'INPUT' || e.tagName === 'SELECT' || e.tagName === 'TEXTAREA' || e.tagName === 'OUTPUT') {
    e.value = value;
  } else {
    e.textContent = value;
  }
}

/* Ignore programmatic .value writes to a number field while the user is typing in it (set by syncFromNum).
   Page code that reformats or clamps the field on every input otherwise eats keystrokes ("40" -> "5.0").
   The blur commit clears __novaNumberEditing before writing, so the committed value is still shown. */
/* Commit a typed number: show the value the slider actually holds (clamped/stepped), also on pages that define
   their own syncFromNum. Runs on 'change' (blur or Enter). */
document.addEventListener('change', function (ev) {
  var t = ev.target;
  if (!t || t.tagName !== 'INPUT' || t.type !== 'number') return;
  var m = (t.getAttribute('oninput') || '').match(/syncFromNum\(\s*'([^']+)'\s*,\s*'([^']+)'\s*\)/);
  if (!m || m[2] !== t.id) return;
  t.__novaNumberCommitting = true;
  try { syncToNum(m[1], m[2]); } finally { t.__novaNumberCommitting = false; }
}, true);

function novaGuardNumberValue(e) {
  if (!e || e.__novaValueGuarded) return;
  var desc = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
  if (!desc || !desc.set || !desc.get) return;
  e.__novaValueGuarded = true;
  Object.defineProperty(e, 'value', {
    configurable: true,
    enumerable: desc.enumerable,
    get: function () { return desc.get.call(this); },
    set: function (v) {
      if (this.__novaNumberEditing && !this.__novaNumberCommitting && document.activeElement === this) return;
      desc.set.call(this, v);
    }
  });
}

function syncFromNum(slId, numId) {
  var sl = document.getElementById(slId);
  var e = document.getElementById(numId);
  if (!sl || !e) return;
  var editing = document.activeElement === e && !e.__novaNumberCommitting;
  if (editing) {
    e.__novaNumberEditing = true;
    novaGuardNumberValue(e);
    if (!e.__novaNumberBlurBound) {
      e.__novaNumberBlurBound = true;
      e.addEventListener('blur', function () {
        if (!e.__novaNumberEditing) return;
        e.__novaNumberEditing = false;
        e.__novaNumberCommitting = true;
        try {
          syncFromNum(slId, numId);
          syncToNum(slId, numId);
        } finally {
          e.__novaNumberCommitting = false;
        }
      });
    }
  }
  var scale = parseFloat(e.dataset.scale || e.dataset.sliderScale || sl.dataset.numScale || '1');
  if (!isFinite(scale) || scale === 0) scale = 1;
  var v = parseFloat(e.value);
  if (!isFinite(v)) return;
  var modelValue = v / scale;
  if (sl.min !== '' && isFinite(+sl.min)) modelValue = Math.max(+sl.min, modelValue);
  if (sl.max !== '' && isFinite(+sl.max)) modelValue = Math.min(+sl.max, modelValue);
  sl.value = modelValue;
  sl.dispatchEvent(new Event('input', { bubbles: true }));
  sl.dispatchEvent(new Event('change', { bubbles: true }));
}

/* === Slider Track Fill === */
function pct(el) {
  var v = (el.value - el.min) / (el.max - el.min) * 100;
  el.style.setProperty('--pct', v + '%');
}

/* === Universal Display Update (replaces per-tool updateSlider/bindSlider/wire/sv) === */
function _setVal(id, v) {
  var el = document.getElementById(id);
  if (!el) return;
  if (novaNumberIsEditing(el)) return;
  if (el.tagName === 'INPUT' || el.tagName === 'SELECT') el.value = v;
  else el.textContent = v;
}

function _getVal(id, fallback) {
  var el = document.getElementById(id);
  if (!el) return fallback !== undefined ? fallback : 0;
  var v = parseFloat(el.tagName === 'INPUT' || el.tagName === 'SELECT' ? el.value : el.textContent);
  return isNaN(v) ? (fallback !== undefined ? fallback : 0) : v;
}

/* Universal slider update: set display value + track fill
   Supports: updateSlider(el, valId, dec, unit)   — dec=number, unit=string
             updateSlider(el, valId, fmt)          — fmt=function(value)->string
             updateSlider(el)                      — track fill only           */
function updateSlider(el, valId, dec, unit) {
  if (typeof el === 'string') el = document.getElementById(el);
  if (!el) return;
  var v = parseFloat(el.value);
  if (valId) {
    var tgt = document.getElementById(valId);
    if (tgt && !novaNumberIsEditing(tgt)) {
      if (typeof dec === 'function') {
        var fmtVal = dec(v);
        if (tgt.tagName === 'INPUT') tgt.value = v;
        else tgt.textContent = fmtVal;
      } else {
        var txt = isNaN(dec) ? String(v) : v.toFixed(dec);
        if (unit) txt += ' ' + unit;
        if (tgt.tagName === 'INPUT') tgt.value = isNaN(dec) ? String(v) : v.toFixed(dec);
        else tgt.textContent = txt;
      }
    }
  }
  pct(el);
}

function updateslider(el, valId, dec, unit) {
  return updateSlider(el, valId, dec, unit);
}

function updateSliderUnits(el, valId, unit, dec) {
  updateSlider(el, valId, dec === undefined ? 0 : dec, unit || '');
}

function updateSliderDollar(el, valId, dec) {
  updateSlider(el, valId, dec === undefined ? 0 : dec, '$');
}

function updateSliderDollarUnit(el, valId, dec) {
  updateSlider(el, valId, dec === undefined ? 0 : dec, '$/unit');
}

function syncNum(numId, slId) {
  return syncFromNum(slId, numId);
}

/* === Safe fallbacks for legacy inline controls === */
(function () {
  function collectSnapshot(kind) {
    var stats = Array.prototype.slice.call(document.querySelectorAll('.stat-card')).map(function (card) {
      return card.innerText.replace(/\s+/g, ' ').trim();
    }).filter(Boolean);
    var inputs = Array.prototype.slice.call(document.querySelectorAll('input,select')).map(function (el) {
      var label = '';
      var group = el.closest('.param-group,.form-group,.ctrl-group,.control-group');
      if (group) {
        var labelEl = group.querySelector('label,.param-name,.control-label');
        if (labelEl) label = labelEl.textContent.replace(/\s+/g, ' ').trim();
      }
      return {
        id: el.id || el.name || '',
        label: label,
        value: el.value
      };
    }).filter(function (item) { return item.id || item.label; });
    return {
      kind: kind || 'snapshot',
      title: document.title,
      path: location.pathname,
      savedAt: new Date().toISOString(),
      stats: stats,
      inputs: inputs
    };
  }

  function showFallbackStatus(text) {
    var target = document.querySelector('.saved-orbits-list,[id*="saved" i],.btn-group');
    if (!target) return;
    var note = document.createElement('div');
    note.className = 'nova-save-status';
    note.textContent = text;
    note.style.cssText = 'margin-top:8px;font-size:.78rem;color:#6c757d;';
    target.appendChild(note);
    setTimeout(function () {
      if (note.parentNode) note.parentNode.removeChild(note);
    }, 2400);
  }

  function saveGeneric(kind) {
    try {
      localStorage.setItem('novasolver:last-saved:' + location.pathname + ':' + kind, JSON.stringify(collectSnapshot(kind)));
      showFallbackStatus('Saved locally.');
    } catch (e) {
      showFallbackStatus('Unable to save in this browser.');
    }
  }

  function clearGeneric() {
    try {
      Object.keys(localStorage).forEach(function (key) {
        if (key.indexOf('novasolver:last-saved:' + location.pathname + ':') === 0) localStorage.removeItem(key);
      });
      showFallbackStatus('Saved data cleared.');
    } catch (e) {
      showFallbackStatus('Unable to clear saved data.');
    }
  }

  window.__novaSaveGeneric = saveGeneric;
  window.__novaClearSavedGeneric = clearGeneric;

  function defineFallback(name, fn) {
    if (typeof window[name] !== 'function') window[name] = fn;
  }

  [
    'saveResult',
    'saveSnapshot',
    'saveTrajectory',
    'saveWaveform',
    'saveEnergyCurve',
    'saveCurrentCurve',
    'saveTrace',
    'saveEntry',
    'saveState',
    'saveBH',
    'saveOrbit'
  ].forEach(function (name) {
    defineFallback(name, function () { saveGeneric(name); });
  });

  ['clearSaved', 'clearSavedBH'].forEach(function (name) {
    defineFallback(name, clearGeneric);
  });

  defineFallback('update', function () {
    if (typeof window.updateSim === 'function') return window.updateSim();
    if (typeof window.compute === 'function') return window.compute();
  });

  defineFallback('calculate', function () {
    if (typeof window.compute === 'function') return window.compute();
    if (typeof window.updateSim === 'function') return window.updateSim();
  });
})();

/* === NovaSolver auto recompute bridge === */
(function () {
  var pending = false;
  function scheduleFromControl(ev) {
    var el = ev && ev.target;
    if (!el || !el.matches) return;
    if (!el.matches('input[type=range],input[type=number],input[type=checkbox],input[type=radio],select')) return;
    if (el.closest && el.closest('[data-nova-no-auto-recompute],.no-auto-recompute')) return;
    if (pending) return;
    pending = true;
    setTimeout(function () {
      pending = false;
      try {
        if (typeof window.richToolUpdate === 'function') return window.richToolUpdate();
        if (typeof window.updateSim === 'function') return window.updateSim();
        if (typeof window.compute === 'function') return window.compute();
        if (typeof window.calculate === 'function') return window.calculate();
        if (typeof window.update === 'function') return window.update();
      } catch (e) {
        if (window.console && console.warn) console.warn('NovaSolver auto recompute skipped:', e);
      }
    }, 0);
  }
  document.addEventListener('input', scheduleFromControl, true);
  document.addEventListener('change', scheduleFromControl, true);
})();

/* === Safe 3D renderer fallback === */
(function () {
  if (window.NovaViz3D && window.NovaViz3D.createRenderer) return;

  function drawFallback(canvas, width, height) {
    var w = Math.max(1, Math.floor(width || canvas.clientWidth || 640));
    var h = Math.max(1, Math.floor(height || canvas.clientHeight || 320));
    canvas.width = w;
    canvas.height = h;
    canvas.style.width = '100%';
    canvas.style.height = h + 'px';
    var ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.fillStyle = '#0a1929';
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = 'rgba(255,255,255,.16)';
    ctx.lineWidth = 1;
    for (var i = 1; i < 6; i++) {
      ctx.beginPath();
      ctx.moveTo(0, h * i / 6);
      ctx.lineTo(w, h * i / 6);
      ctx.stroke();
    }
    ctx.fillStyle = 'rgba(255,255,255,.82)';
    ctx.font = '600 14px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('3D preview is unavailable in this browser.', w / 2, h / 2 - 8);
    ctx.fillStyle = 'rgba(255,255,255,.58)';
    ctx.font = '12px sans-serif';
    ctx.fillText('The 2D charts and calculation results remain available.', w / 2, h / 2 + 14);
  }

  function fallbackRenderer(options, error) {
    var canvas = options && options.canvas ? options.canvas : document.createElement('canvas');
    canvas.classList.add('nova-webgl-fallback-canvas');
    canvas.dataset.webglFallback = '1';
    var pixelRatio = 1;
    var renderer = {
      domElement: canvas,
      isNovaFallback: true,
      shadowMap: {},
      setPixelRatio: function (ratio) { pixelRatio = ratio || 1; },
      getPixelRatio: function () { return pixelRatio; },
      setSize: function (w, h) { drawFallback(canvas, w, h); },
      setClearColor: function () {},
      clear: function () {},
      render: function () {},
      dispose: function () {},
      setAnimationLoop: function () {},
      getContext: function () { return null; }
    };
    try {
      var host = canvas.parentElement;
      if (host && !host.querySelector('.nova-webgl-fallback-note')) {
        var note = document.createElement('div');
        note.className = 'nova-webgl-fallback-note';
        note.textContent = '3D表示を初期化できない環境です。計算結果と2Dグラフは利用できます。';
        note.style.cssText = 'font-size:.72rem;color:#6c757d;text-align:center;margin-top:6px;';
        host.appendChild(note);
      }
    } catch (_) {}
    if (window.console && console.warn) console.warn('NovaSolver WebGL fallback:', error && error.message ? error.message : error);
    return renderer;
  }

  window.NovaViz3D = window.NovaViz3D || {};
  window.NovaViz3D.createRenderer = function (THREERef, options) {
    try {
      return new THREERef.WebGLRenderer(options || {});
    } catch (error) {
      return fallbackRenderer(options || {}, error);
    }
  };
})();

function saveResult() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveResult'); }
function saveSnapshot() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveSnapshot'); }
function saveTrajectory() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveTrajectory'); }
function saveWaveform() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveWaveform'); }
function saveEnergyCurve() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveEnergyCurve'); }
function saveCurrentCurve() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveCurrentCurve'); }
function saveTrace() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveTrace'); }
function saveEntry() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveEntry'); }
function saveState() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveState'); }
function saveBH() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveBH'); }
function saveOrbit() { if (window.__novaSaveGeneric) return window.__novaSaveGeneric('saveOrbit'); }
function clearSaved() { if (window.__novaClearSavedGeneric) return window.__novaClearSavedGeneric(); }
function clearSavedBH() { if (window.__novaClearSavedGeneric) return window.__novaClearSavedGeneric(); }
function update() {
  if (typeof window.updateSim === 'function') return window.updateSim();
  if (typeof window.compute === 'function') return window.compute();
}
function calculate() {
  if (typeof window.compute === 'function') return window.compute();
  if (typeof window.updateSim === 'function') return window.updateSim();
}
function toggleAnim() {
  if (typeof window.toggleAnimation === 'function') return window.toggleAnimation();
  if (typeof window.startStop === 'function') return window.startStop();
}

/* === FAQ Toggle === */
function toggleFaq(btn) {
  var item = btn.closest('.faq-item');
  if (item) item.classList.toggle('open');
}

/* === Init: set --pct on all range inputs === */
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('input[type=range]').forEach(pct);
});

/* === Auto-tab multi-chart rows ===
   Older pages often stacked two or more chart cards inside `.charts-row`,
   which made parameter-to-chart comparison cumbersome. If a row has multiple
   visual children and no explicit tabs, create compact tabs at runtime. */
(function () {
  function titleFromPane(pane, index) {
    var title = pane.querySelector && pane.querySelector('.chart-title');
    if (title && title.textContent.trim()) {
      return title.textContent.trim().replace(/\s+/g, ' ');
    }
    var canvas = pane.matches && pane.matches('canvas') ? pane : pane.querySelector && pane.querySelector('canvas');
    var id = canvas && canvas.id ? canvas.id : 'Chart ' + (index + 1);
    return id
      .replace(/Chart$/i, '')
      .replace(/([a-z])([A-Z])/g, '$1 $2')
      .replace(/[-_]+/g, ' ')
      .trim() || ('Chart ' + (index + 1));
  }

  function refreshCharts(pane) {
    if (!window.Chart || !pane) return;
    requestAnimationFrame(function () {
      pane.querySelectorAll('canvas').forEach(function (canvas) {
        var chart = Chart.getChart(canvas);
        if (!chart) return;
        if (typeof chart.resize === 'function') chart.resize();
        if (typeof chart.update === 'function') chart.update('none');
      });
    });
  }

  function initAutoChartTabs() {
    document.querySelectorAll('.charts-row').forEach(function (row, rowIndex) {
      if (row.dataset.autoChartTabs === '1') return;
      if (row.previousElementSibling && row.previousElementSibling.classList && row.previousElementSibling.classList.contains('viz-tabs')) return;
      if (row.querySelector('.viz-tabs,[role="tablist"]')) return;

      var panes = Array.prototype.slice.call(row.children).filter(function (child) {
        return child && (
          (child.matches && child.matches('canvas,svg,.chart-card,.chart-card-inline')) ||
          (child.querySelector && child.querySelector('canvas,svg,.chart-card,.chart-card-inline'))
        );
      });
      if (panes.length < 2) return;

      var tabs = document.createElement('div');
      tabs.className = 'viz-tabs auto-viz-tabs';
      tabs.setAttribute('role', 'tablist');
      tabs.setAttribute('aria-label', 'Chart view');

      panes.forEach(function (pane, index) {
        var panelId = pane.id || 'autoChartPanel' + rowIndex + '_' + index;
        pane.id = panelId;
        pane.classList.add('chart-pane');
        pane.setAttribute('role', 'tabpanel');
        pane.hidden = index !== 0;

        var button = document.createElement('button');
        button.type = 'button';
        button.className = 'viz-tab' + (index === 0 ? ' active' : '');
        button.setAttribute('role', 'tab');
        button.setAttribute('aria-selected', index === 0 ? 'true' : 'false');
        button.setAttribute('aria-controls', panelId);
        button.textContent = titleFromPane(pane, index);
        button.addEventListener('click', function () {
          panes.forEach(function (otherPane, paneIndex) {
            var active = paneIndex === index;
            otherPane.hidden = !active;
            otherPane.classList.toggle('active', active);
          });
          tabs.querySelectorAll('.viz-tab').forEach(function (otherButton, buttonIndex) {
            var active = buttonIndex === index;
            otherButton.classList.toggle('active', active);
            otherButton.setAttribute('aria-selected', active ? 'true' : 'false');
          });
          refreshCharts(pane);
        });
        tabs.appendChild(button);
      });

      row.dataset.autoChartTabs = '1';
      row.parentNode.insertBefore(tabs, row);
      refreshCharts(panes[0]);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAutoChartTabs);
  } else {
    initAutoChartTabs();
  }
})();

/* === Tabbed chart cards: hide the wrapper when its only chart canvas is hidden === */
function syncChartCardVisibility() {
  document.querySelectorAll('.chart-card').forEach(function (card) {
    var canvases = [];
    Array.prototype.forEach.call(card.children, function (child) {
      if (child.tagName && child.tagName.toLowerCase() === 'canvas') canvases.push(child);
      if (child.classList && child.classList.contains('canvas-wrap')) {
        Array.prototype.forEach.call(child.children, function (wrapped) {
          if (wrapped.tagName && wrapped.tagName.toLowerCase() === 'canvas') canvases.push(wrapped);
        });
      }
    });
    if (canvases.length !== 1) return;

    var canvas = canvases[0];
    var hidden = canvas.hidden || canvas.style.display === 'none';
    if (hidden) {
      card.dataset.autoHiddenByCanvas = '1';
      card.style.display = 'none';
    } else if (card.dataset.autoHiddenByCanvas === '1') {
      card.style.display = '';
      delete card.dataset.autoHiddenByCanvas;
    }
  });
}

window.syncChartCardVisibility = syncChartCardVisibility;

function initChartCardVisibilitySync() {
  syncChartCardVisibility();
  var observer = new MutationObserver(syncChartCardVisibility);
  observer.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['style', 'hidden'],
    subtree: true
  });
  setTimeout(syncChartCardVisibility, 0);
  setTimeout(syncChartCardVisibility, 150);
  setTimeout(syncChartCardVisibility, 600);
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initChartCardVisibilitySync);
} else {
  initChartCardVisibilitySync();
}
window.addEventListener('load', syncChartCardVisibility);

/* === Chart/tab refresh ===
   Chart.js canvases initialized inside hidden tabs can keep a zero-size layout
   until they are explicitly resized after the tab becomes visible. */
function refreshToolVisuals() {
  var run = function () {
    if (typeof window.compute === 'function') {
      try { window.compute(); } catch (e) {}
    }
    if (window.Chart && Chart.instances) {
      var instances = Chart.instances;
      var list = typeof instances.forEach === 'function'
        ? instances
        : Object.keys(instances).map(function (key) { return instances[key]; });
      list.forEach(function (chart) {
        if (!chart) return;
        if (typeof chart.resize === 'function') chart.resize();
        if (typeof chart.update === 'function') chart.update('none');
      });
    }
    if (window.Chart && typeof Chart.getChart === 'function') {
      document.querySelectorAll('canvas').forEach(function (canvas) {
        var chart = Chart.getChart(canvas);
        if (!chart) return;
        if (typeof chart.resize === 'function') chart.resize();
        if (typeof chart.update === 'function') chart.update('none');
      });
    }
    window.dispatchEvent(new Event('resize'));
    syncChartCardVisibility();
  };
  setTimeout(run, 0);
  setTimeout(run, 40);
  setTimeout(run, 80);
  setTimeout(run, 120);
  setTimeout(run, 180);
  setTimeout(run, 360);
}

window.refreshToolVisuals = refreshToolVisuals;

document.addEventListener('click', function (event) {
  if (event.target.closest('.tab-btn,.viz-tab,[role="tab"]')) {
    refreshToolVisuals();
  }
});

/* === MathJax fallback ===
   When the MathJax CDN is blocked or a page has an older config, raw TeX can
   leak into formula cards. Keep the simulator readable by converting common
   TeX fragments to plain text only if MathJax did not render anything. */
(function () {
  var mathContainers = '.formula-box,.theory-box,.fblock,.explanation,.exp-card,.chart-card,.faq-a';
  var skipTags = { SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, TEXTAREA: 1, PRE: 1, CODE: 1, KBD: 1, SAMP: 1 };

  function mathRendered() {
    return !!document.querySelector('mjx-container,.MathJax');
  }

  function plainTeX(input) {
    var s = input;
    var greek = {
      alpha: 'alpha', beta: 'beta', gamma: 'gamma', delta: 'delta',
      Delta: 'Delta', lambda: 'lambda', Lambda: 'Lambda', mu: 'mu',
      nu: 'nu', pi: 'pi', rho: 'rho', sigma: 'sigma', theta: 'theta',
      omega: 'omega', Omega: 'Omega', phi: 'phi', psi: 'psi',
      epsilon: 'epsilon', varepsilon: 'epsilon'
    };
    for (var i = 0; i < 6; i++) {
      s = s.replace(/\\(?:dfrac|tfrac|frac)\{([^{}]+)\}\{([^{}]+)\}/g, '($1)/($2)');
      s = s.replace(/\\sqrt\{([^{}]+)\}/g, 'sqrt($1)');
      s = s.replace(/\\text\{([^{}]+)\}/g, '$1');
    }
    Object.keys(greek).forEach(function (key) {
      s = s.replace(new RegExp('\\\\' + key + '\\b', 'g'), greek[key]);
    });
    return s
      .replace(/\\(?:left|right|bigl|bigr|Bigl|Bigr)/g, '')
      .replace(/\\(?:cdot|times)\b/g, '*')
      .replace(/\\(?:leq|le)\b/g, '<=')
      .replace(/\\(?:geq|ge)\b/g, '>=')
      .replace(/\\approx\b/g, '~')
      .replace(/\\pm\b/g, '+/-')
      .replace(/\\partial\b/g, 'partial')
      .replace(/\\nabla\b/g, 'nabla')
      .replace(/\\sum\b/g, 'sum')
      .replace(/\\int\b/g, 'int')
      .replace(/\\quad\b|\\qquad\b/g, ' ')
      .replace(/\\,/g, ' ')
      .replace(/\\;/g, ' ')
      .replace(/\\!/g, '')
      .replace(/\\[a-zA-Z]+/g, '')
      .replace(/[{}]/g, '')
      .replace(/\s{2,}/g, ' ')
      .trim();
  }

  function cleanText(text) {
    if (!/[\\$]/.test(text)) return text;
    var out = text
      .replace(/\$\$([\s\S]*?)\$\$/g, function (_, expr) { return plainTeX(expr); })
      .replace(/\$([^$\n]{1,160})\$/g, function (m, expr) {
        var token = expr.trim();
        var looksLikeVariable = /^[A-Za-z][A-Za-z0-9]*$/.test(token);
        var looksLikeFormula = /[A-Za-z]/.test(token) && /[\\_^{}=<>+\-*/(),]/.test(token);
        return looksLikeVariable || looksLikeFormula ? plainTeX(expr) : m;
      });
    if (/\\(?:frac|dfrac|tfrac|sqrt|sum|text|quad|partial|nabla|Delta|alpha|beta|gamma|lambda|theta|omega)\b/.test(out)) {
      out = plainTeX(out);
    }
    return out;
  }

  // A MathJax loader on the page gets 15 s to arrive before raw TeX is flattened (slow mobile links used to lose the formulas).
  var mathT0 = Date.now();
  var mathFailed = false;
  function mathPending() {
    if (mathFailed) return false;
    if (!window.MathJax && !document.querySelector('script[src*="tex-chtml"],script[src*="mathjax"]')) return false;
    return Date.now() - mathT0 < 15000;
  }
  document.addEventListener('error', function (event) {
    var t = event.target;
    if (t && t.tagName === 'SCRIPT' && /mathjax|tex-chtml/i.test(t.src || '')) { mathFailed = true; sanitizeRawMath(); }
  }, true);

  function sanitizeRawMath() {
    if (!document.body || mathRendered() || mathPending()) return;
    var roots = Array.prototype.slice.call(document.querySelectorAll(mathContainers));
    if (roots.indexOf(document.body) === -1) roots.push(document.body);
    roots.forEach(function (root) {
      var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
        acceptNode: function (node) {
          var parent = node.parentElement;
          if (!parent || skipTags[parent.tagName]) return NodeFilter.FILTER_REJECT;
          if (!/[\\$]/.test(node.nodeValue || '')) return NodeFilter.FILTER_REJECT;
          return NodeFilter.FILTER_ACCEPT;
        }
      });
      var nodes = [];
      while (walker.nextNode()) nodes.push(walker.currentNode);
      nodes.forEach(function (node) {
        var cleaned = cleanText(node.nodeValue);
        if (cleaned !== node.nodeValue) node.nodeValue = cleaned;
      });
      Array.prototype.forEach.call(root.querySelectorAll('p,li,span,.formula-box,.theory-box'), function (el) {
        if (el.querySelector('input,select,textarea,button,canvas,svg,table')) return;
        var text = el.textContent || '';
        if (!/[\\$]/.test(text)) return;
        var cleaned = cleanText(text);
        if (cleaned !== text) el.textContent = cleaned;
      });
    });
  }

  function scheduleRawMathFallback() {
    setTimeout(sanitizeRawMath, 1200);
    setTimeout(sanitizeRawMath, 3200);
    setTimeout(sanitizeRawMath, 6000);
    setTimeout(sanitizeRawMath, 16000);
  }

  function initRawMathObserver() {
    if (!document.body || mathRendered()) return;
    var timer = null;
    var observer = new MutationObserver(function () {
      if (mathRendered()) {
        observer.disconnect();
        return;
      }
      clearTimeout(timer);
      timer = setTimeout(sanitizeRawMath, 120);
    });
    observer.observe(document.body, { childList: true, characterData: true, subtree: true });
    setTimeout(function () { observer.disconnect(); }, 20000);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      scheduleRawMathFallback();
      initRawMathObserver();
    });
  } else {
    scheduleRawMathFallback();
    initRawMathObserver();
  }
  window.addEventListener('load', function () {
    scheduleRawMathFallback();
    initRawMathObserver();
  });
})();
