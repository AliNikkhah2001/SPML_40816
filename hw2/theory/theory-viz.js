/* SPML HW2 theory interactive diagrams (canvas) + Mermaid + Pyodide playgrounds */
(function () {
  "use strict";

  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      if (k === "text") n.textContent = attrs[k];
      else if (k === "html") n.innerHTML = attrs[k];
      else n.setAttribute(k, attrs[k]);
    });
    (kids || []).forEach(function (c) { if (c) n.appendChild(c); });
    return n;
  }

  function slider(label, min, max, step, value, oninput) {
    var lab = el("label", null, [
      el("span", { text: label }),
      (function () {
        var inp = el("input", { type: "range", min: String(min), max: String(max), step: String(step), value: String(value) });
        inp.addEventListener("input", function () { oninput(parseFloat(inp.value)); });
        return inp;
      })(),
    ]);
    return lab;
  }

  function setupCanvas(host, w, h) {
    var c = el("canvas", { width: String(w), height: String(h) });
    host.appendChild(c);
    return c.getContext("2d");
  }

  function clear(ctx, w, h) {
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = "#fffef9";
    ctx.fillRect(0, 0, w, h);
  }

  /* ---------- widgets ---------- */

  function vizMeanValueRadius(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Mean-value certificate: height m vs drop L_g ε" }));
    var state = { m: 5, Lg: 2, eps: 2.0 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 220);
    host.appendChild(readout);

    function draw() {
      var W = 640, H = 220;
      clear(ctx, W, H);
      var x0 = 80, yBase = 170, scaleY = 18, scaleX = 90;
      // axis
      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath(); ctx.moveTo(40, yBase); ctx.lineTo(600, yBase); ctx.stroke();
      // clean height
      var hPix = state.m * scaleY;
      ctx.fillStyle = "#1f4e79";
      ctx.fillRect(x0 - 8, yBase - hPix, 16, hPix);
      ctx.fillStyle = "#1c1915";
      ctx.font = "13px Georgia";
      ctx.fillText("m=" + state.m.toFixed(1), x0 - 18, yBase - hPix - 8);
      // ball radius mark
      var rPix = state.eps * scaleX;
      ctx.strokeStyle = "#8a5a12";
      ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.arc(x0, yBase, Math.min(rPix, 160), Math.PI, 0); ctx.stroke();
      ctx.setLineDash([]);
      // drop arrow
      var drop = state.Lg * state.eps;
      var lower = state.m - drop;
      ctx.strokeStyle = "#7a3030";
      ctx.beginPath();
      ctx.moveTo(x0 + 40, yBase - hPix);
      ctx.lineTo(x0 + 40 + Math.min(rPix, 140), yBase - Math.max(lower, 0) * scaleY);
      ctx.stroke();
      ctx.fillStyle = lower > 0 ? "#2f5d3a" : "#7a3030";
      ctx.fillText("lower bound m−L_gε = " + lower.toFixed(2), 220, 36);
      ctx.fillText(lower > 0 ? "certified: sign stays +" : "certificate fails (not an attack proof)", 220, 56);
      readout.textContent = "ε=" + state.eps.toFixed(2) + "  L_g=" + state.Lg.toFixed(2) +
        "  drop=" + drop.toFixed(2) + "  threshold m/L_g=" + (state.m / state.Lg).toFixed(2);
    }

    controls.appendChild(slider("m", 1, 8, 0.1, state.m, function (v) { state.m = v; draw(); }));
    controls.appendChild(slider("L_g", 0.5, 5, 0.1, state.Lg, function (v) { state.Lg = v; draw(); }));
    controls.appendChild(slider("ε", 0, 4, 0.05, state.eps, function (v) { state.eps = v; draw(); }));
    draw();
  }

  function vizMarginRadius(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Two logits sliding toward each other (factor 2)" }));
    var state = { M: 2, Lz: 1, eps: 0.7 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 200);
    host.appendChild(readout);

    function draw() {
      var W = 640, H = 200;
      clear(ctx, W, H);
      var yL = 70, yR = 130, x0 = 80, scale = 80;
      var lead = 5, chal = lead - state.M;
      var lead2 = lead - state.Lz * state.eps;
      var chal2 = chal + state.Lz * state.eps;
      function mark(y, v, color, label) {
        var x = x0 + v * scale;
        ctx.fillStyle = color;
        ctx.beginPath(); ctx.arc(x, y, 8, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#1c1915";
        ctx.font = "13px Georgia";
        ctx.fillText(label + " " + v.toFixed(2), x + 12, y + 4);
      }
      ctx.strokeStyle = "#ddd4c6";
      ctx.beginPath(); ctx.moveTo(40, 100); ctx.lineTo(600, 100); ctx.stroke();
      mark(yL, lead, "#1f4e79", "leader");
      mark(yR, chal, "#8a5a12", "runner-up");
      // arrows to worst-case
      ctx.strokeStyle = "#7a3030";
      ctx.beginPath();
      ctx.moveTo(x0 + lead * scale, yL);
      ctx.lineTo(x0 + lead2 * scale, yL);
      ctx.moveTo(x0 + chal * scale, yR);
      ctx.lineTo(x0 + chal2 * scale, yR);
      ctx.stroke();
      mark(yL, lead2, "#2f5d3a", "worst leader");
      mark(yR, chal2, "#7a3030", "worst rival");
      var safe = lead2 > chal2;
      readout.textContent = "M=" + state.M.toFixed(2) + "  2 L_z ε=" + (2 * state.Lz * state.eps).toFixed(2) +
        "  radius M/(2L_z)=" + (state.M / (2 * state.Lz)).toFixed(2) +
        (safe ? "  → still unique ŷ" : "  → gap eaten (tie/flip possible)");
    }
    controls.appendChild(slider("M", 0.5, 4, 0.1, state.M, function (v) { state.M = v; draw(); }));
    controls.appendChild(slider("L_z", 0.5, 3, 0.1, state.Lz, function (v) { state.Lz = v; draw(); }));
    controls.appendChild(slider("ε", 0, 2.5, 0.05, state.eps, function (v) { state.eps = v; draw(); }));
    draw();
  }

  function vizIntervalBounds(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Interval bounds: lower on ŷ vs uppers on rivals" }));
    var state = { under: 4.2, o1: 3.9, o2: 2.0 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 180);
    host.appendChild(readout);
    function bar(y, lo, hi, color, label) {
      ctx.fillStyle = color;
      ctx.fillRect(80 + lo * 40, y, Math.max(4, (hi - lo) * 40), 18);
      ctx.fillStyle = "#1c1915";
      ctx.font = "13px Georgia";
      ctx.fillText(label, 10, y + 14);
    }
    function draw() {
      clear(ctx, 640, 180);
      bar(40, state.under, state.under + 0.05, "#1f4e79", "ŷ lower");
      bar(80, 0, state.o1, "#8a5a12", "rival 1 ≤");
      bar(120, 0, state.o2, "#8a5a12", "rival 2 ≤");
      var ok = state.under > state.o1 && state.under > state.o2;
      readout.textContent = ok
        ? "underline z_ŷ > all overline z_j → ŷ certified on the ball"
        : "bound fails: some rival upper meets/beats the leader lower";
    }
    controls.appendChild(slider("ŷ lower", 2, 6, 0.1, state.under, function (v) { state.under = v; draw(); }));
    controls.appendChild(slider("rival1 upper", 0, 6, 0.1, state.o1, function (v) { state.o1 = v; draw(); }));
    controls.appendChild(slider("rival2 upper", 0, 6, 0.1, state.o2, function (v) { state.o2 = v; draw(); }));
    draw();
  }

  function vizRobustRisk(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Robust-risk sandwich R ≤ R_rob ≤ R + L_ℓ ε" }));
    var state = { R: 0.25, L: 1.5, eps: 0.15 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 180);
    host.appendChild(readout);
    function draw() {
      clear(ctx, 640, 180);
      var lo = state.R, hi = state.R + state.L * state.eps;
      var x0 = 80, scale = 400;
      ctx.fillStyle = "#cfe0cf";
      ctx.fillRect(x0 + lo * scale, 70, Math.max(2, (hi - lo) * scale), 40);
      ctx.fillStyle = "#1f4e79";
      ctx.fillRect(x0 + lo * scale - 2, 60, 4, 60);
      ctx.fillStyle = "#7a3030";
      ctx.fillRect(x0 + hi * scale - 2, 60, 4, 60);
      ctx.fillStyle = "#1c1915";
      ctx.font = "13px Georgia";
      ctx.fillText("R", x0 + lo * scale - 6, 50);
      ctx.fillText("R+Lε", x0 + hi * scale - 16, 50);
      ctx.fillText("R_rob lives in this band", x0 + lo * scale + 8, 130);
      readout.textContent = "R=" + state.R.toFixed(3) + "  upper=" + hi.toFixed(3) + "  gap≤" + (state.L * state.eps).toFixed(3);
    }
    controls.appendChild(slider("R", 0, 0.8, 0.01, state.R, function (v) { state.R = v; draw(); }));
    controls.appendChild(slider("L_ℓ", 0.2, 3, 0.05, state.L, function (v) { state.L = v; draw(); }));
    controls.appendChild(slider("ε", 0, 0.5, 0.01, state.eps, function (v) { state.eps = v; draw(); }));
    draw();
  }

  function vizFirstOrderMax(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Linearized inner max: worst δ aligns with ∇ℓ" }));
    var state = { gx: 3, gy: -4, eps: 0.8 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 260);
    host.appendChild(readout);
    function draw() {
      clear(ctx, 640, 260);
      var cx = 220, cy = 130, sc = 50;
      var gnorm = Math.hypot(state.gx, state.gy) || 1;
      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath(); ctx.arc(cx, cy, state.eps * sc, 0, Math.PI * 2); ctx.stroke();
      // gradient
      ctx.strokeStyle = "#1f4e79";
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + state.gx * 12, cy - state.gy * 12);
      ctx.stroke();
      // worst δ
      var dx = state.eps * state.gx / gnorm, dy = state.eps * state.gy / gnorm;
      ctx.fillStyle = "#7a3030";
      ctx.beginPath(); ctx.arc(cx + dx * sc, cy - dy * sc, 6, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#1c1915";
      ctx.font = "13px Georgia";
      ctx.fillText("∇ℓ", cx + state.gx * 12 + 6, cy - state.gy * 12);
      ctx.fillText("δ★", cx + dx * sc + 8, cy - dy * sc);
      readout.textContent = "‖∇ℓ‖=" + gnorm.toFixed(2) + "  max ∇ᵀδ = ε‖∇ℓ‖ = " + (state.eps * gnorm).toFixed(3);
    }
    controls.appendChild(slider("∇_x", -5, 5, 0.1, state.gx, function (v) { state.gx = v; draw(); }));
    controls.appendChild(slider("∇_y", -5, 5, 0.1, state.gy, function (v) { state.gy = v; draw(); }));
    controls.appendChild(slider("ε", 0.1, 2, 0.05, state.eps, function (v) { state.eps = v; draw(); }));
    draw();
  }

  function vizGradReg(host) {
    host.appendChild(el("p", { class: "viz-title", text: "AT ≈ clean loss + ε‖∇ℓ‖ (local linear view)" }));
    var state = { loss: 0.4, g: 2.0, eps: 0.2 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 180);
    host.appendChild(readout);
    function draw() {
      clear(ctx, 640, 180);
      var proxy = state.loss + state.eps * state.g;
      ctx.fillStyle = "#1f4e79";
      ctx.fillRect(80, 140 - state.loss * 120, 70, state.loss * 120);
      ctx.fillStyle = "#8a5a12";
      ctx.fillRect(180, 140 - state.eps * state.g * 120, 70, state.eps * state.g * 120);
      ctx.fillStyle = "#2f5d3a";
      ctx.fillRect(320, 140 - proxy * 120, 70, proxy * 120);
      ctx.fillStyle = "#1c1915";
      ctx.font = "13px Georgia";
      ctx.fillText("ℓ", 100, 160);
      ctx.fillText("ε‖∇ℓ‖", 185, 160);
      ctx.fillText("proxy", 335, 160);
      readout.textContent = "proxy = " + proxy.toFixed(3) + "  (limitation: ignores curvature / non-smooth kinks)";
    }
    controls.appendChild(slider("ℓ", 0, 1, 0.01, state.loss, function (v) { state.loss = v; draw(); }));
    controls.appendChild(slider("‖∇ℓ‖", 0, 5, 0.1, state.g, function (v) { state.g = v; draw(); }));
    controls.appendChild(slider("ε", 0, 0.5, 0.01, state.eps, function (v) { state.eps = v; draw(); }));
    draw();
  }

  function vizZooLoss(host) {
    host.appendChild(el("p", { class: "viz-title", text: "ZOO hinge f vs logit gaps (κ slider)" }));
    var state = { zt: 0, z2: 1.2, z3: -0.4, kappa: 0 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 180);
    host.appendChild(readout);
    function draw() {
      clear(ctx, 640, 180);
      var inner = Math.max(state.z2 - state.zt, state.z3 - state.zt);
      var f = Math.max(inner, -state.kappa);
      ctx.fillStyle = "#1f4e79";
      ctx.fillRect(100, 90 - f * 40, 80, Math.abs(f) * 40 + 2);
      ctx.fillStyle = "#1c1915";
      ctx.font = "13px Georgia";
      ctx.fillText("f=" + f.toFixed(2), 110, 40);
      ctx.fillText("inner max gap=" + inner.toFixed(2), 220, 40);
      ctx.fillText(f === -state.kappa ? "saturated at −κ" : "active hinge", 220, 60);
      readout.textContent = "f=max{max_j≠t (z_j−z_t), −κ}";
    }
    controls.appendChild(slider("z_t", -2, 2, 0.1, state.zt, function (v) { state.zt = v; draw(); }));
    controls.appendChild(slider("z₂", -2, 3, 0.1, state.z2, function (v) { state.z2 = v; draw(); }));
    controls.appendChild(slider("z₃", -2, 3, 0.1, state.z3, function (v) { state.z3 = v; draw(); }));
    controls.appendChild(slider("κ", 0, 2, 0.1, state.kappa, function (v) { state.kappa = v; draw(); }));
    draw();
  }

  function vizTaylorFd(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Taylor: central difference keeps odd powers" }));
    var state = { h: 0.4 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 200);
    host.appendChild(readout);
    function phi(s) { return Math.sin(s) + 0.15 * s * s * s; } // φ' (0)=1, φ'''(0)=0.9
    function draw() {
      clear(ctx, 640, 200);
      var h = state.h, cx = 320, cy = 120, scx = 180, scy = 50;
      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath(); ctx.moveTo(40, cy); ctx.lineTo(600, cy); ctx.stroke();
      ctx.strokeStyle = "#1f4e79";
      ctx.beginPath();
      for (var i = 0; i <= 100; i++) {
        var s = -1.2 + 2.4 * i / 100;
        var x = cx + s * scx, y = cy - phi(s) * scy;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      function dot(s, color) {
        ctx.fillStyle = color;
        ctx.beginPath(); ctx.arc(cx + s * scx, cy - phi(s) * scy, 5, 0, Math.PI * 2); ctx.fill();
      }
      dot(-h, "#8a5a12"); dot(h, "#8a5a12"); dot(0, "#2f5d3a");
      var ghat = (phi(h) - phi(-h)) / (2 * h);
      var trueg = 1; // φ'(0)
      readout.textContent = "ĝ=" + ghat.toFixed(4) + "  φ'(0)≈" + trueg.toFixed(4) +
        "  |err|=" + Math.abs(ghat - trueg).toFixed(4) + "  (odd cubic term → O(h²))";
    }
    controls.appendChild(slider("h", 0.05, 1.0, 0.01, state.h, function (v) { state.h = v; draw(); }));
    draw();
  }

  function vizCentralDiff(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Error bound B h²/6 and 2d query cost" }));
    var state = { h: 0.2, B: 12, d: 50 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 180);
    host.appendChild(readout);
    function draw() {
      clear(ctx, 640, 180);
      var err = state.B * state.h * state.h / 6;
      var queries = 2 * state.d;
      ctx.fillStyle = "#7a3030";
      ctx.fillRect(80, 140 - Math.min(120, err * 400), 90, Math.min(120, err * 400));
      ctx.fillStyle = "#1f4e79";
      ctx.fillRect(240, 140 - Math.min(120, queries / 8), 90, Math.min(120, queries / 8));
      ctx.fillStyle = "#1c1915";
      ctx.font = "13px Georgia";
      ctx.fillText("bound B h²/6", 70, 160);
      ctx.fillText("queries 2d", 250, 160);
      readout.textContent = "h=" + state.h.toFixed(3) + "  bound=" + err.toFixed(5) + "  queries=" + queries;
    }
    controls.appendChild(slider("h", 0.01, 0.5, 0.01, state.h, function (v) { state.h = v; draw(); }));
    controls.appendChild(slider("B", 1, 40, 1, state.B, function (v) { state.B = v; draw(); }));
    controls.appendChild(slider("d", 2, 200, 1, state.d, function (v) { state.d = v; draw(); }));
    draw();
  }

  function vizKinkExample(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Kink at x=0: left/right slopes vs central ĝ" }));
    var state = { h: 0.3 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 220);
    host.appendChild(readout);
    function f(x) { return Math.max(1 + x, 1 - 2 * x); }
    function draw() {
      clear(ctx, 640, 220);
      var cx = 320, cy = 160, scx = 140, scy = 40;
      ctx.strokeStyle = "#1f4e79";
      ctx.beginPath();
      for (var i = 0; i <= 100; i++) {
        var x = -1.2 + 2.4 * i / 100;
        var X = cx + x * scx, Y = cy - f(x) * scy;
        if (i === 0) ctx.moveTo(X, Y); else ctx.lineTo(X, Y);
      }
      ctx.stroke();
      var h = state.h;
      ctx.fillStyle = "#8a5a12";
      [[-h, f(-h)], [0, f(0)], [h, f(h)]].forEach(function (p) {
        ctx.beginPath(); ctx.arc(cx + p[0] * scx, cy - p[1] * scy, 5, 0, Math.PI * 2); ctx.fill();
      });
      var ghat = (f(h) - f(-h)) / (2 * h);
      var right = (f(h) - f(0)) / h;
      var left = (f(0) - f(-h)) / h;
      readout.textContent = "left≈" + left.toFixed(3) + "  right≈" + right.toFixed(3) +
        "  central ĝ=" + ghat.toFixed(3) + "  (averages the two one-sided slopes)";
    }
    controls.appendChild(slider("h", 0.05, 1, 0.01, state.h, function (v) { state.h = v; draw(); }));
    draw();
  }

  function vizNesLogpi(host) {
    host.appendChild(el("p", { class: "viz-title", text: "NES search cloud N(x, σ²I) and score ξ/σ" }));
    var state = { sigma: 0.6 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 240);
    host.appendChild(readout);
    var pts = [];
    function resample() {
      pts = [];
      for (var i = 0; i < 60; i++) {
        pts.push([gauss(), gauss()]);
      }
    }
    function gauss() {
      var u = 1 - Math.random(), v = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    }
    resample();
    function draw() {
      clear(ctx, 640, 240);
      var cx = 320, cy = 120, sc = 70 / Math.max(state.sigma, 0.2);
      ctx.fillStyle = "#1c1915";
      ctx.beginPath(); ctx.arc(cx, cy, 4, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath(); ctx.arc(cx, cy, state.sigma * sc, 0, Math.PI * 2); ctx.stroke();
      pts.forEach(function (p) {
        ctx.fillStyle = "rgba(31,78,121,0.55)";
        ctx.beginPath();
        ctx.arc(cx + p[0] * state.sigma * sc, cy - p[1] * state.sigma * sc, 3, 0, Math.PI * 2);
        ctx.fill();
      });
      readout.textContent = "w=x+σξ · ∇_x log π = ξ/σ · cloud radius scales with σ";
    }
    controls.appendChild(slider("σ", 0.15, 1.5, 0.05, state.sigma, function (v) { state.sigma = v; draw(); }));
    var btn = el("button", { type: "button", text: "Resample ξ" });
    btn.addEventListener("click", function () { resample(); draw(); });
    controls.appendChild(btn);
    draw();
  }

  function vizNesGrad(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Monte-Carlo NES gradient on S(w)=w₁ at x=0" }));
    var state = { n: 200, sigma: 0.5 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 180);
    host.appendChild(readout);
    function gauss() {
      var u = 1 - Math.random(), v = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    }
    function draw() {
      clear(ctx, 640, 180);
      var acc = [0, 0];
      for (var i = 0; i < state.n; i++) {
        var xi0 = gauss(), xi1 = gauss();
        var S = state.sigma * xi0;
        acc[0] += S * xi0 / state.sigma;
        acc[1] += S * xi1 / state.sigma;
      }
      var g0 = acc[0] / state.n, g1 = acc[1] / state.n;
      ctx.fillStyle = "#1f4e79";
      ctx.fillRect(120, 140 - g0 * 60, 50, g0 * 60);
      ctx.fillStyle = "#8a5a12";
      ctx.fillRect(240, 140 - g1 * 60, 50, g1 * 60);
      ctx.strokeStyle = "#2f5d3a";
      ctx.beginPath(); ctx.moveTo(100, 140 - 60); ctx.lineTo(180, 140 - 60); ctx.stroke();
      ctx.fillStyle = "#1c1915";
      ctx.font = "13px Georgia";
      ctx.fillText("ĝ₁ (true 1)", 110, 160);
      ctx.fillText("ĝ₂ (true 0)", 230, 160);
      readout.textContent = "ĝ≈(" + g0.toFixed(3) + ", " + g1.toFixed(3) + ") with n=" + state.n;
    }
    controls.appendChild(slider("n", 20, 2000, 20, state.n, function (v) { state.n = v; draw(); }));
    controls.appendChild(slider("σ", 0.2, 1.5, 0.05, state.sigma, function (v) { state.sigma = v; draw(); }));
    var btn = el("button", { type: "button", text: "Resample" });
    btn.addEventListener("click", draw);
    controls.appendChild(btn);
    draw();
  }

  function vizAntithetic(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Antithetic pairs ±ξ cut odd noise" }));
    var state = { m: 40, sigma: 0.5 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 200);
    host.appendChild(readout);
    function gauss() {
      var u = 1 - Math.random(), v = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    }
    function draw() {
      clear(ctx, 640, 200);
      var cx = 320, cy = 100, sc = 55;
      ctx.fillStyle = "#1c1915";
      ctx.beginPath(); ctx.arc(cx, cy, 3, 0, Math.PI * 2); ctx.fill();
      for (var i = 0; i < Math.min(state.m, 30); i++) {
        var x = gauss(), y = gauss();
        ctx.strokeStyle = "rgba(122,48,48,0.45)";
        ctx.beginPath();
        ctx.moveTo(cx + x * state.sigma * sc, cy - y * state.sigma * sc);
        ctx.lineTo(cx - x * state.sigma * sc, cy + y * state.sigma * sc);
        ctx.stroke();
        ctx.fillStyle = "#1f4e79";
        ctx.beginPath(); ctx.arc(cx + x * state.sigma * sc, cy - y * state.sigma * sc, 3, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#8a5a12";
        ctx.beginPath(); ctx.arc(cx - x * state.sigma * sc, cy + y * state.sigma * sc, 3, 0, Math.PI * 2); ctx.fill();
      }
      readout.textContent = "m pairs → n=2m=" + (2 * state.m) + " queries · each line is one antithetic ±ξ";
    }
    controls.appendChild(slider("m pairs", 5, 80, 1, state.m, function (v) { state.m = v; draw(); }));
    controls.appendChild(slider("σ", 0.2, 1.5, 0.05, state.sigma, function (v) { state.sigma = v; draw(); }));
    var btn = el("button", { type: "button", text: "Resample" });
    btn.addEventListener("click", draw);
    controls.appendChild(btn);
    draw();
  }

  function vizW1CubedMean(host) {
    host.appendChild(el("p", { class: "viz-title", text: "S(w)=w₁³: pair terms Z_i vs ∇S(0)=0" }));
    var state = { m: 200, sigma: 0.5 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 180);
    host.appendChild(readout);
    function gauss() {
      var u = 1 - Math.random(), v = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    }
    function draw() {
      clear(ctx, 640, 180);
      var sum = 0, abs = 0;
      for (var i = 0; i < state.m; i++) {
        var v = gauss();
        var Z = (Math.pow(state.sigma * v, 3) * v - Math.pow(state.sigma * (-v), 3) * (-v)) / (2 * state.sigma);
        sum += Z; abs += Math.abs(Z);
      }
      var mean = sum / state.m;
      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath(); ctx.moveTo(40, 90); ctx.lineTo(600, 90); ctx.stroke();
      ctx.fillStyle = mean >= 0 ? "#1f4e79" : "#7a3030";
      ctx.fillRect(300, mean >= 0 ? 90 - mean * 40 : 90, 40, Math.abs(mean) * 40 + 1);
      readout.textContent = "mean Z≈" + mean.toFixed(4) + "  mean|Z|≈" + (abs / state.m).toFixed(4) +
        "  ∇S(0)=0 · antithetic keeps the cubic estimator centered";
    }
    controls.appendChild(slider("m", 20, 2000, 20, state.m, function (v) { state.m = v; draw(); }));
    controls.appendChild(slider("σ", 0.2, 1.2, 0.05, state.sigma, function (v) { state.sigma = v; draw(); }));
    var btn = el("button", { type: "button", text: "Resample" });
    btn.addEventListener("click", draw);
    controls.appendChild(btn);
    draw();
  }

  function vizW1CubedMse(host) {
    host.appendChild(el("p", { class: "viz-title", text: "MSE scale vs n, d, σ for cubic score (sketch)" }));
    var state = { n: 200, d: 20, sigma: 0.5 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var ctx = setupCanvas(host, 640, 180);
    host.appendChild(readout);
    function scale(n, d, s) { return Math.pow(s, 4) * (15 + 3 * (d - 1)) / n; }
    function draw() {
      clear(ctx, 640, 180);
      var val = scale(state.n, state.d, state.sigma);
      ctx.fillStyle = "#7a3030";
      ctx.fillRect(100, 140 - Math.min(120, val * 80), 100, Math.min(120, val * 80));
      ctx.fillStyle = "#1c1915";
      ctx.font = "13px Georgia";
      ctx.fillText("illustrative σ⁴(15+3(d−1))/n", 90, 160);
      readout.textContent = "scale≈" + val.toFixed(4) + "  (see walkthrough for the exact HW constants)";
    }
    controls.appendChild(slider("n", 40, 2000, 20, state.n, function (v) { state.n = v; draw(); }));
    controls.appendChild(slider("d", 2, 100, 1, state.d, function (v) { state.d = v; draw(); }));
    controls.appendChild(slider("σ", 0.2, 1.5, 0.05, state.sigma, function (v) { state.sigma = v; draw(); }));
    draw();
  }

  var WIDGETS = {
    "mean-value-radius": vizMeanValueRadius,
    "margin-radius": vizMarginRadius,
    "interval-bounds": vizIntervalBounds,
    "robust-risk": vizRobustRisk,
    "first-order-max": vizFirstOrderMax,
    "grad-reg": vizGradReg,
    "zoo-loss": vizZooLoss,
    "taylor-fd": vizTaylorFd,
    "central-diff": vizCentralDiff,
    "kink-example": vizKinkExample,
    "nes-logpi": vizNesLogpi,
    "nes-grad": vizNesGrad,
    "antithetic": vizAntithetic,
    "w1-cubed-mean": vizW1CubedMean,
    "w1-cubed-mse": vizW1CubedMse,
  };

  function mountViz(root) {
    root.querySelectorAll("[data-viz]").forEach(function (host) {
      if (host.dataset.mounted) return;
      host.dataset.mounted = "1";
      var id = host.getAttribute("data-viz");
      var fn = WIDGETS[id];
      if (fn) fn(host);
      else host.appendChild(el("p", { text: "Unknown viz: " + id }));
    });
  }

  /* Mermaid */
  async function mountMermaid(root) {
    var nodes = root.querySelectorAll("pre.mermaid");
    if (!nodes.length) return;
    try {
      var mermaid = (await import("https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs")).default;
      mermaid.initialize({ startOnLoad: false, theme: "neutral", securityLevel: "strict" });
      var i = 0;
      for (var n of nodes) {
        if (n.dataset.rendered) continue;
        n.dataset.rendered = "1";
        var code = n.textContent;
        var id = "mmd-" + (i++) + "-" + Math.random().toString(36).slice(2, 7);
        try {
          var out = await mermaid.render(id, code);
          var wrap = document.createElement("div");
          wrap.innerHTML = out.svg;
          n.replaceWith(wrap);
        } catch (err) {
          n.textContent = "Mermaid error: " + err;
        }
      }
    } catch (e) {
      console.warn("Mermaid load failed", e);
    }
  }

  /* Playgrounds (Pyodide) — reuse shared pattern if present, else local */
  var pyodidePromise = null;
  function loadPyodideOnce() {
    if (pyodidePromise) return pyodidePromise;
    pyodidePromise = new Promise(function (resolve, reject) {
      if (typeof loadPyodide === "function") {
        loadPyodide({ indexURL: "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/" }).then(resolve, reject);
        return;
      }
      var s = document.createElement("script");
      s.src = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js";
      s.onload = function () {
        loadPyodide({ indexURL: "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/" }).then(resolve, reject);
      };
      s.onerror = reject;
      document.head.appendChild(s);
    });
    return pyodidePromise;
  }

  function mountPlaygrounds(root) {
    root.querySelectorAll("pre.playground").forEach(function (node) {
      if (node.dataset.enhanced) return;
      node.dataset.enhanced = "1";
      var code = node.textContent;
      var wrap = el("div", { class: "playground-widget" });
      var ta = el("textarea", { class: "playground-code" });
      ta.value = code.trim();
      ta.rows = Math.min(16, Math.max(6, ta.value.split("\n").length + 1));
      var run = el("button", { type: "button", class: "playground-run", text: "Run Python" });
      var out = el("pre", { class: "playground-out", text: "Output will appear here." });
      run.addEventListener("click", async function () {
        out.textContent = "Running…";
        try {
          var py = await loadPyodideOnce();
          out.textContent = "";
          py.setStdout({ batched: function (s) { out.textContent += s; } });
          await py.runPythonAsync(ta.value);
          if (!out.textContent) out.textContent = "(ok, no stdout)";
        } catch (err) {
          out.textContent = String(err);
        }
      });
      wrap.appendChild(ta); wrap.appendChild(run); wrap.appendChild(out);
      node.replaceWith(wrap);
    });
  }

  function enhance(root) {
    root = root || document;
    mountViz(root);
    mountPlaygrounds(root);
    mountMermaid(root);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { enhance(document); });
  } else {
    enhance(document);
  }
  window.SPMLTheoryViz = { enhance: enhance, widgets: Object.keys(WIDGETS) };
})();
