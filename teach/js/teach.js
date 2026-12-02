/**
 * SPML interactive teaching deck.
 * Loads content/manifest.json → modules → flat slide list.
 * Add topics by editing manifest + adding a module JSON file.
 */
(function () {
  const state = {
    manifest: null,
    modules: {},
    slides: [], // { moduleId, moduleTitle, sectionTitle, indexInModule, slide }
    flatIndex: 0
  };

  const els = {};

  function $(sel) { return document.querySelector(sel); }

  function typeset(el) {
    if (window.MathJax && MathJax.typesetPromise) {
      return MathJax.typesetPromise([el]).catch(function () {});
    }
    return Promise.resolve();
  }

  async function loadJSON(path) {
    const res = await fetch(path);
    if (!res.ok) throw new Error("Failed to load " + path);
    return res.json();
  }

  function buildFlatList(manifest, modules) {
    const out = [];
    for (const section of manifest.sections) {
      for (const modRef of section.modules) {
        const mod = modules[modRef.id];
        if (!mod) {
          console.warn("Missing module", modRef.id);
          continue;
        }
        (mod.slides || []).forEach(function (slide, i) {
          out.push({
            moduleId: mod.id,
            moduleTitle: mod.title,
            sectionId: section.id,
            sectionTitle: section.title,
            indexInModule: i,
            slide: slide
          });
        });
      }
    }
    return out;
  }

  function renderTOC() {
    const toc = els.toc;
    toc.innerHTML = "";
    const manifest = state.manifest;
    let running = 0;
    for (const section of manifest.sections) {
      const details = document.createElement("details");
      details.open = true;
      const summary = document.createElement("summary");
      summary.textContent = section.title;
      details.appendChild(summary);
      const ul = document.createElement("ul");
      for (const modRef of section.modules) {
        const mod = state.modules[modRef.id];
        if (!mod) continue;
        const count = (mod.slides || []).length;
        const start = running;
        running += count;
        const li = document.createElement("li");
        const btn = document.createElement("button");
        btn.type = "button";
        btn.dataset.start = String(start);
        btn.innerHTML = "<strong>" + escapeHtml(mod.title) + "</strong><br><span style='opacity:.75'>" + count + " slides</span>";
        btn.addEventListener("click", function () {
          goTo(start);
          closeMobileNav();
        });
        li.appendChild(btn);
        ul.appendChild(li);
      }
      details.appendChild(ul);
      toc.appendChild(details);
    }
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function linkList(items, emptyText) {
    if (!items || !items.length) return "<p class='muted'>" + emptyText + "</p>";
    return "<ul>" + items.map(function (it) {
      const href = it.path || it.url || "#";
      const extra = it.pages ? " <span style='color:var(--muted)'>(pp. " + escapeHtml(it.pages) + ")</span>" : "";
      const note = it.note ? " — " + escapeHtml(it.note) : "";
      return "<li><a href=\"" + href + "\" target=\"_blank\" rel=\"noopener\">" + escapeHtml(it.label || href) + "</a>" + extra + note + "</li>";
    }).join("") + "</ul>";
  }

  function renderPlots(container, plots) {
    if (!plots || !plots.length) return;
    plots.forEach(function (plot) {
      const wrap = document.createElement("div");
      wrap.className = "plot-wrap";
      const canvas = document.createElement("canvas");
      canvas.width = plot.width || 640;
      canvas.height = plot.height || 320;
      wrap.appendChild(canvas);
      if (plot.caption) {
        const cap = document.createElement("div");
        cap.className = "plot-cap";
        cap.textContent = plot.caption;
        wrap.appendChild(cap);
      }
      container.appendChild(wrap);
      drawPlot(canvas, plot);
    });
  }

  function drawPlot(canvas, plot) {
    const ctx = canvas.getContext("2d");
    const w = canvas.width;
    const h = canvas.height;
    ctx.fillStyle = "#fffdf9";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#ddd4c6";
    ctx.strokeRect(0.5, 0.5, w - 1, h - 1);

    if (plot.type === "lp-balls-2d") {
      const cx = w / 2, cy = h / 2, s = Math.min(w, h) * 0.32;
      function poly(pts, color) {
        ctx.beginPath();
        pts.forEach(function (p, i) {
          const x = cx + p[0] * s, y = cy - p[1] * s;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        });
        ctx.closePath();
        ctx.strokeStyle = color;
        ctx.lineWidth = 2.5;
        ctx.stroke();
      }
      // axes
      ctx.strokeStyle = "#cfc5b6";
      ctx.beginPath(); ctx.moveTo(40, cy); ctx.lineTo(w - 40, cy); ctx.moveTo(cx, 30); ctx.lineTo(cx, h - 30); ctx.stroke();
      poly([[1, 0], [0, 1], [-1, 0], [0, -1]], "#8b3a2b"); // l1
      ctx.beginPath();
      ctx.arc(cx, cy, s, 0, Math.PI * 2);
      ctx.strokeStyle = "#2f5d3a";
      ctx.stroke(); // l2
      poly([[1, 1], [-1, 1], [-1, -1], [1, -1]], "#5a5348"); // linf
      ctx.fillStyle = "#5a5348";
      ctx.font = "14px system-ui";
      ctx.fillText("ℓ₁", cx + s * 0.7, cy - s * 0.15);
      ctx.fillText("ℓ₂", cx + s * 0.55, cy - s * 0.55);
      ctx.fillText("ℓ∞", cx + s * 0.85, cy + s * 0.85);
      return;
    }

    if (plot.type === "logistic-loss") {
      const pad = 40;
      ctx.strokeStyle = "#cfc5b6";
      ctx.beginPath();
      ctx.moveTo(pad, h - pad); ctx.lineTo(w - pad, h - pad);
      ctx.moveTo(pad, pad); ctx.lineTo(pad, h - pad);
      ctx.stroke();
      ctx.beginPath();
      ctx.strokeStyle = "#8b3a2b";
      ctx.lineWidth = 2.5;
      for (let i = 0; i <= 200; i++) {
        const m = -4 + 8 * (i / 200); // margin
        const L = Math.log(1 + Math.exp(-m));
        const x = pad + ((m + 4) / 8) * (w - 2 * pad);
        const y = h - pad - (L / 4.5) * (h - 2 * pad);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.fillStyle = "#5a5348";
      ctx.font = "13px system-ui";
      ctx.fillText("signed margin →", w - 140, h - 16);
      ctx.fillText("loss", 8, 24);
      return;
    }

    if (plot.type === "volume-shell") {
      const pad = 50;
      ctx.strokeStyle = "#cfc5b6";
      ctx.beginPath();
      ctx.moveTo(pad, h - pad); ctx.lineTo(w - pad, h - pad);
      ctx.moveTo(pad, pad); ctx.lineTo(pad, h - pad);
      ctx.stroke();
      ctx.beginPath();
      ctx.strokeStyle = "#8b3a2b";
      ctx.lineWidth = 2.5;
      const d = plot.d || 20;
      for (let i = 0; i <= 200; i++) {
        const r = i / 200;
        const cdf = Math.pow(r, d); // P(R <= r) for uniform in ball ~ r^d
        const x = pad + r * (w - 2 * pad);
        const y = h - pad - cdf * (h - 2 * pad);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.fillStyle = "#5a5348";
      ctx.font = "13px system-ui";
      ctx.fillText("radius r", w / 2 - 20, h - 16);
      ctx.fillText("P(R ≤ r) = r^d", pad + 8, pad + 8);
      return;
    }

    if (plot.type === "fgsm-box") {
      const x0 = w * 0.18, y0 = h * 0.18, bw = w * 0.42, bh = h * 0.58;
      // L∞ box
      ctx.strokeStyle = "#5a5348";
      ctx.lineWidth = 2;
      ctx.strokeRect(x0, y0, bw, bh);
      ctx.fillStyle = "rgba(90,83,72,0.06)";
      ctx.fillRect(x0, y0, bw, bh);
      // clean point x
      const cx = x0 + bw * 0.42, cy = y0 + bh * 0.58;
      ctx.fillStyle = "#1a1814";
      ctx.beginPath(); ctx.arc(cx, cy, 5, 0, Math.PI * 2); ctx.fill();
      ctx.font = "14px system-ui";
      ctx.fillText("x", cx + 8, cy - 8);
      // gradient arrow (not necessarily to corner)
      const gx = cx + 55, gy = cy - 35;
      ctx.strokeStyle = "#2f5d3a";
      ctx.lineWidth = 2;
      ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(gx, gy); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = "#2f5d3a";
      ctx.fillText("∇L (raw)", gx + 6, gy);
      // FGSM step to corner matching sign pattern (+, −) → top-right of box in canvas y-down
      const cornerX = x0 + bw - 6, cornerY = y0 + 6;
      ctx.strokeStyle = "#8b3a2b";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cornerX, cornerY);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(cornerX, cornerY);
      ctx.lineTo(cornerX - 12, cornerY + 4);
      ctx.lineTo(cornerX - 4, cornerY + 12);
      ctx.closePath();
      ctx.fillStyle = "#8b3a2b";
      ctx.fill();
      ctx.fillText("ε sign(∇L) → corner", x0 + bw + 10, y0 + 18);
      ctx.fillStyle = "#5a5348";
      ctx.font = "12px system-ui";
      ctx.fillText("‖δ‖∞ ≤ ε", x0, y0 + bh + 18);
      ctx.fillText("sign pattern picks a vertex", x0, y0 + bh + 36);
      return;
    }
  }

  function renderSlide() {
    const item = state.slides[state.flatIndex];
    if (!item) return;
    const s = item.slide;
    els.crumb.textContent = item.sectionTitle + " · " + item.moduleTitle;
    els.progress.textContent = (state.flatIndex + 1) + " / " + state.slides.length;

    const html = [];
    html.push('<div class="kicker">' + escapeHtml(item.moduleTitle) + " · slide " + (item.indexInModule + 1) + "</div>");
    html.push("<h2>" + (s.title || "") + "</h2>");
    if (s.lead) html.push('<p class="lead">' + s.lead + "</p>");
    html.push('<div class="body">' + (s.html || "") + "</div>");

    const host = els.slide;
    host.innerHTML = html.join("");

    renderPlots(host, s.plots);

    if (s.quiz && s.quiz.length) {
      const quizHost = document.createElement("div");
      quizHost.setAttribute("data-quiz", JSON.stringify(s.quiz));
      host.appendChild(quizHost);
    }

    if (window.CoursePlayground) {
      window.CoursePlayground.enhance(host);
      window.CoursePlayground.enhanceQuizzes(host);
    }

    if (s.sources && s.sources.length) {
      const div = document.createElement("div");
      div.className = "sources";
      div.innerHTML = "<h4>Further reading (local + links)</h4>" + linkList(s.sources, "");
      host.appendChild(div);
    }
    if (s.videos && s.videos.length) {
      const div = document.createElement("div");
      div.className = "videos";
      div.innerHTML = "<h4>Videos for intuition</h4>" + linkList(s.videos, "");
      host.appendChild(div);
    }

    // TOC active
    els.toc.querySelectorAll("button").forEach(function (btn) {
      const start = Number(btn.dataset.start);
      const mod = state.modules[item.moduleId];
      const end = start + ((mod && mod.slides) ? mod.slides.length : 0);
      // find matching module start
      btn.classList.toggle("active", state.flatIndex >= start && state.flatIndex < start + 500);
    });
    // better active: mark module whose range contains index
    let running = 0;
    els.toc.querySelectorAll("button").forEach(function (btn) {
      const start = Number(btn.dataset.start);
      const modId = Object.keys(state.modules).find(function () { return false; });
      void modId;
      btn.classList.remove("active");
    });
    running = 0;
    for (const section of state.manifest.sections) {
      for (const modRef of section.modules) {
        const mod = state.modules[modRef.id];
        if (!mod) continue;
        const start = running;
        const end = running + mod.slides.length;
        const btn = els.toc.querySelector('button[data-start="' + start + '"]');
        if (btn) btn.classList.toggle("active", state.flatIndex >= start && state.flatIndex < end);
        running = end;
      }
    }

    els.prev.disabled = state.flatIndex <= 0;
    els.next.disabled = state.flatIndex >= state.slides.length - 1;
    typeset(host);
    location.hash = "s=" + state.flatIndex;
  }

  function goTo(i) {
    state.flatIndex = Math.max(0, Math.min(state.slides.length - 1, i));
    renderSlide();
    els.frame.scrollTop = 0;
  }

  function next() { goTo(state.flatIndex + 1); }
  function prev() { goTo(state.flatIndex - 1); }

  function closeMobileNav() {
    els.sidebar.classList.remove("open-mobile");
    els.backdrop.classList.remove("show");
  }

  async function init() {
    els.toc = $("#toc");
    els.slide = $("#slide");
    els.frame = $(".slide-frame");
    els.crumb = $("#crumb");
    els.progress = $("#progress");
    els.prev = $("#btn-prev");
    els.next = $("#btn-next");
    els.sidebar = $("#sidebar");
    els.backdrop = $("#backdrop");

    state.manifest = await loadJSON("content/manifest.json");
    const loads = [];
    for (const section of state.manifest.sections) {
      for (const modRef of section.modules) {
        loads.push(
          loadJSON("content/modules/" + modRef.id + ".json").then(function (mod) {
            state.modules[modRef.id] = mod;
          })
        );
      }
    }
    await Promise.all(loads);
    state.slides = buildFlatList(state.manifest, state.modules);
    renderTOC();

    els.prev.addEventListener("click", prev);
    els.next.addEventListener("click", next);
    $("#btn-toc").addEventListener("click", function () {
      els.sidebar.classList.toggle("open-mobile");
      els.backdrop.classList.toggle("show");
    });
    els.backdrop.addEventListener("click", closeMobileNav);

    document.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight" || e.key === "PageDown" || e.key === " ") {
        if (e.target.matches("input,textarea")) return;
        e.preventDefault();
        next();
      } else if (e.key === "ArrowLeft" || e.key === "PageUp") {
        e.preventDefault();
        prev();
      } else if (e.key === "Escape") closeMobileNav();
    });

    let start = 0;
    const m = location.hash.match(/s=(\d+)/);
    if (m) start = Number(m[1]) || 0;
    goTo(start);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
