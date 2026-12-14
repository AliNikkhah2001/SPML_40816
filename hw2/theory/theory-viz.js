/* SPML HW2 theory interactive diagrams — geometry checked against canvas screenshots. */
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
    var inp = el("input", {
      type: "range", min: String(min), max: String(max),
      step: String(step), value: String(value),
    });
    var val = el("span", { class: "viz-val", text: formatNum(value) });
    inp.addEventListener("input", function () {
      var v = parseFloat(inp.value);
      val.textContent = formatNum(v);
      oninput(v);
    });
    return el("label", null, [el("span", { text: label + " " }), inp, val]);
  }

  function formatNum(v) {
    if (!isFinite(v)) return String(v);
    var a = Math.abs(v);
    if (a >= 100) return v.toFixed(1);
    if (a >= 10) return v.toFixed(2);
    return v.toFixed(3).replace(/\.?0+$/, "") || "0";
  }

  function setupCanvas(host, w, h) {
    var c = el("canvas", { width: String(w), height: String(h) });
    // Keep CSS aspect = bitmap aspect so circles stay circles / tangents stay correct.
    c.style.width = "100%";
    c.style.maxWidth = w + "px";
    c.style.height = "auto";
    c.style.aspectRatio = w + " / " + h;
    host.appendChild(c);
    return { canvas: c, ctx: c.getContext("2d"), W: w, H: h };
  }

  function clear(ctx, W, H) {
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = "#fffef9";
    ctx.fillRect(0, 0, W, H);
  }

  function drawAxes(ctx, x0, y0, x1, y1) {
    ctx.strokeStyle = "#c9c2b4";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(x0, y0); ctx.lineTo(x1, y0);
    ctx.moveTo(x0, y0); ctx.lineTo(x0, y1);
    ctx.stroke();
  }

  function arrow(ctx, x0, y0, x1, y1, color) {
    var dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1;
    var ux = dx / L, uy = dy / L;
    ctx.strokeStyle = color;
    ctx.fillStyle = color;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    ctx.lineTo(x1, y1);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x1 - 8 * ux + 4 * uy, y1 - 8 * uy - 4 * ux);
    ctx.lineTo(x1 - 8 * ux - 4 * uy, y1 - 8 * uy + 4 * ux);
    ctx.closePath();
    ctx.fill();
  }

  function label(ctx, text, x, y, color) {
    ctx.fillStyle = color || "#1c1915";
    ctx.font = "13px Georgia, serif";
    ctx.fillText(text, x, y);
  }

  /* ---------- widgets ---------- */

  /** P1.1 — Lipschitz supporting line (slope −L_g) from height m; ε band. */
  function vizMeanValueRadius(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Mean-value certificate: supporting slope −L_g from height m" }));
    var state = { m: 5, Lg: 2, eps: 2.0 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 260);
    host.appendChild(readout);

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var padL = 56, padR = 24, padT = 36, padB = 40;
      var xMax = Math.max(state.eps * 1.35, 1.2);
      var yMax = Math.max(state.m * 1.15, 1);
      var yMin = Math.min(state.m - state.Lg * xMax, -0.5);
      function X(t) { return padL + (t / xMax) * (W - padL - padR); }
      function Y(g) { return padT + (1 - (g - yMin) / (yMax - yMin)) * (H - padT - padB); }

      drawAxes(ctx, padL, Y(0), W - padR, padT);
      label(ctx, "t (distance)", W - 90, Y(0) + 18, "#5c564c");
      label(ctx, "g", 18, padT + 8, "#5c564c");

      // True linear worst-case path g(t)=m−L_g t (attains the Lip bound).
      ctx.strokeStyle = "#1f4e79";
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(X(0), Y(state.m));
      ctx.lineTo(X(xMax), Y(state.m - state.Lg * xMax));
      ctx.stroke();
      label(ctx, "worst path g(t)=m−L_g t", X(xMax * 0.42), Y(state.m - state.Lg * xMax * 0.42) - 10, "#1f4e79");

      // Clean height marker at t=0.
      ctx.fillStyle = "#1f4e79";
      ctx.beginPath(); ctx.arc(X(0), Y(state.m), 5, 0, Math.PI * 2); ctx.fill();
      label(ctx, "m=" + state.m.toFixed(1), X(0) + 8, Y(state.m) - 8);

      // ε band [0,ε]
      ctx.fillStyle = "rgba(138,90,18,0.10)";
      ctx.fillRect(X(0), padT, X(state.eps) - X(0), H - padT - padB);
      ctx.strokeStyle = "#8a5a12";
      ctx.setLineDash([5, 4]);
      ctx.beginPath();
      ctx.moveTo(X(state.eps), padT);
      ctx.lineTo(X(state.eps), Y(0));
      ctx.stroke();
      ctx.setLineDash([]);
      label(ctx, "ε", X(state.eps) - 6, Y(0) + 16, "#8a5a12");

      // Value at ε on the supporting line (this IS the lower bound).
      var gEps = state.m - state.Lg * state.eps;
      ctx.fillStyle = gEps > 0 ? "#2f5d3a" : "#7a3030";
      ctx.beginPath(); ctx.arc(X(state.eps), Y(gEps), 6, 0, Math.PI * 2); ctx.fill();
      // Horizontal guide to axis
      ctx.strokeStyle = gEps > 0 ? "#2f5d3a" : "#7a3030";
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      ctx.moveTo(padL, Y(gEps));
      ctx.lineTo(X(state.eps), Y(gEps));
      ctx.stroke();
      ctx.setLineDash([]);
      label(ctx, "m−L_gε=" + gEps.toFixed(2), padL + 6, Y(gEps) - 8, gEps > 0 ? "#2f5d3a" : "#7a3030");

      // Zero line for sign flip
      if (yMin < 0 && yMax > 0) {
        ctx.strokeStyle = "#c9c2b4";
        ctx.beginPath();
        ctx.moveTo(padL, Y(0));
        ctx.lineTo(W - padR, Y(0));
        ctx.stroke();
      }

      var thr = state.m / state.Lg;
      readout.textContent =
        "supporting slope = −L_g · lower bound at ε is m−L_gε=" + gEps.toFixed(3) +
        " · certified iff ε < m/L_g=" + thr.toFixed(3) +
        (gEps > 0 ? " → sign stays +" : " → certificate fails");
    }

    controls.appendChild(slider("m", 1, 8, 0.1, state.m, function (v) { state.m = v; draw(); }));
    controls.appendChild(slider("L_g", 0.5, 5, 0.1, state.Lg, function (v) { state.Lg = v; draw(); }));
    controls.appendChild(slider("ε", 0, 4, 0.05, state.eps, function (v) { state.eps = v; draw(); }));
    draw();
  }

  /** P1.2 — two logits on a shared vertical score axis; intervals of width L_z ε. */
  function vizMarginRadius(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Margin M eaten by 2 L_z ε (leader down, rival up)" }));
    var state = { M: 2, Lz: 1, eps: 0.7 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 280);
    host.appendChild(readout);

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var lead0 = 5, chal0 = lead0 - state.M;
      var move = state.Lz * state.eps;
      var lead1 = lead0 - move, chal1 = chal0 + move;
      var yMin = Math.min(chal0, lead1) - 0.8;
      var yMax = Math.max(lead0, chal1) + 0.8;
      var padT = 28, padB = 36, padL = 70;
      function Y(v) { return padT + (1 - (v - yMin) / (yMax - yMin)) * (H - padT - padB); }

      // Shared score axis
      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath();
      ctx.moveTo(padL, padT);
      ctx.lineTo(padL, H - padB);
      ctx.stroke();
      label(ctx, "logit", 18, padT + 6, "#5c564c");

      var xL = 160, xR = 420;
      // Clean positions
      ctx.fillStyle = "#1f4e79";
      ctx.beginPath(); ctx.arc(xL, Y(lead0), 7, 0, Math.PI * 2); ctx.fill();
      label(ctx, "leader ŷ  " + lead0.toFixed(2), xL + 14, Y(lead0) + 4, "#1f4e79");

      ctx.fillStyle = "#8a5a12";
      ctx.beginPath(); ctx.arc(xL, Y(chal0), 7, 0, Math.PI * 2); ctx.fill();
      label(ctx, "runner-up  " + chal0.toFixed(2), xL + 14, Y(chal0) + 4, "#8a5a12");

      // Bracket for M
      ctx.strokeStyle = "#5c564c";
      ctx.beginPath();
      ctx.moveTo(xL - 28, Y(lead0));
      ctx.lineTo(xL - 28, Y(chal0));
      ctx.stroke();
      label(ctx, "M", xL - 48, (Y(lead0) + Y(chal0)) / 2 + 4, "#5c564c");

      // Worst-case moves (arrows) and new positions on the right column
      arrow(ctx, xL + 8, Y(lead0), xR - 8, Y(lead1), "#2f5d3a");
      arrow(ctx, xL + 8, Y(chal0), xR - 8, Y(chal1), "#7a3030");

      ctx.fillStyle = "#2f5d3a";
      ctx.beginPath(); ctx.arc(xR, Y(lead1), 7, 0, Math.PI * 2); ctx.fill();
      label(ctx, "worst leader  " + lead1.toFixed(2), xR + 14, Y(lead1) + 4, "#2f5d3a");

      ctx.fillStyle = "#7a3030";
      ctx.beginPath(); ctx.arc(xR, Y(chal1), 7, 0, Math.PI * 2); ctx.fill();
      // Offset label if close
      var dyLab = Math.abs(Y(lead1) - Y(chal1)) < 18 ? 14 : 4;
      label(ctx, "worst rival  " + chal1.toFixed(2), xR + 14, Y(chal1) + dyLab, "#7a3030");

      label(ctx, "clean", xL - 10, H - 14, "#5c564c");
      label(ctx, "after ±L_z ε", xR - 20, H - 14, "#5c564c");

      var gap = lead1 - chal1;
      var rad = state.M / (2 * state.Lz);
      readout.textContent =
        "M=" + state.M.toFixed(2) + " · 2 L_z ε=" + (2 * move).toFixed(2) +
        " · remaining gap=" + gap.toFixed(2) +
        " · radius M/(2L_z)=" + rad.toFixed(2) +
        (gap > 0 ? " → still unique ŷ" : gap === 0 ? " → tie" : " → can flip");
    }

    controls.appendChild(slider("M", 0.5, 4, 0.1, state.M, function (v) { state.M = v; draw(); }));
    controls.appendChild(slider("L_z", 0.5, 3, 0.1, state.Lz, function (v) { state.Lz = v; draw(); }));
    controls.appendChild(slider("ε", 0, 2.5, 0.05, state.eps, function (v) { state.eps = v; draw(); }));
    draw();
  }

  /** P1.3 — shared horizontal score axis; leader lower vs rival uppers. */
  function vizIntervalBounds(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Interval certificate on one shared score axis" }));
    var state = { under: 4.2, o1: 3.9, o2: 2.0 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 220);
    host.appendChild(readout);

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var lo = 0, hi = 6.5;
      var padL = 100, padR = 30, yAxis = 150;
      function X(v) { return padL + ((v - lo) / (hi - lo)) * (W - padL - padR); }

      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath();
      ctx.moveTo(padL, yAxis);
      ctx.lineTo(W - padR, yAxis);
      ctx.stroke();
      for (var t = 0; t <= 6; t++) {
        ctx.beginPath();
        ctx.moveTo(X(t), yAxis - 4);
        ctx.lineTo(X(t), yAxis + 4);
        ctx.stroke();
        label(ctx, String(t), X(t) - 4, yAxis + 18, "#5c564c");
      }

      // Rival upper caps as filled bars from 0
      ctx.fillStyle = "rgba(138,90,18,0.35)";
      ctx.fillRect(X(0), 70, X(state.o1) - X(0), 16);
      ctx.fillRect(X(0), 100, X(state.o2) - X(0), 16);
      ctx.fillStyle = "#8a5a12";
      ctx.fillRect(X(state.o1) - 2, 68, 4, 20);
      ctx.fillRect(X(state.o2) - 2, 98, 4, 20);
      label(ctx, "rival1 ≤ " + state.o1.toFixed(1), 8, 82, "#8a5a12");
      label(ctx, "rival2 ≤ " + state.o2.toFixed(1), 8, 112, "#8a5a12");

      // Leader lower as marker + vertical dashed line across
      ctx.strokeStyle = "#1f4e79";
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(X(state.under), 40);
      ctx.lineTo(X(state.under), yAxis);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = "#1f4e79";
      ctx.beginPath(); ctx.arc(X(state.under), 55, 7, 0, Math.PI * 2); ctx.fill();
      label(ctx, "ŷ lower " + state.under.toFixed(1), X(state.under) + 10, 50, "#1f4e79");

      var ok = state.under > state.o1 && state.under > state.o2;
      readout.textContent = ok
        ? "underline z_ŷ exceeds every rival upper → ŷ certified on the whole ball"
        : "fails: some rival upper ≥ leader lower";
    }

    controls.appendChild(slider("ŷ lower", 2, 6, 0.1, state.under, function (v) { state.under = v; draw(); }));
    controls.appendChild(slider("rival1 upper", 0, 6, 0.1, state.o1, function (v) { state.o1 = v; draw(); }));
    controls.appendChild(slider("rival2 upper", 0, 6, 0.1, state.o2, function (v) { state.o2 = v; draw(); }));
    draw();
  }

  function vizRobustRisk(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Robust-risk sandwich on a shared risk axis" }));
    var state = { R: 0.25, L: 1.5, eps: 0.15 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 200);
    host.appendChild(readout);

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var lo = state.R, hi = state.R + state.L * state.eps;
      var padL = 50, padR = 30, y = 100;
      var maxX = Math.max(hi * 1.25, 0.6);
      function X(v) { return padL + (v / maxX) * (W - padL - padR); }

      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();

      ctx.fillStyle = "rgba(47,93,58,0.18)";
      ctx.fillRect(X(lo), y - 28, Math.max(2, X(hi) - X(lo)), 56);

      ctx.fillStyle = "#1f4e79";
      ctx.fillRect(X(lo) - 2, y - 36, 4, 72);
      label(ctx, "R", X(lo) - 6, y - 44, "#1f4e79");

      ctx.fillStyle = "#7a3030";
      ctx.fillRect(X(hi) - 2, y - 36, 4, 72);
      label(ctx, "R+L_ℓε", X(hi) - 18, y - 44, "#7a3030");

      label(ctx, "R_rob ∈ [R, R+L_ℓε]", X(lo) + 8, y + 50, "#2f5d3a");
      readout.textContent = "R=" + state.R.toFixed(3) + " · upper=" + hi.toFixed(3) + " · gap ≤ " + (state.L * state.eps).toFixed(3);
    }

    controls.appendChild(slider("R", 0, 0.8, 0.01, state.R, function (v) { state.R = v; draw(); }));
    controls.appendChild(slider("L_ℓ", 0.2, 3, 0.05, state.L, function (v) { state.L = v; draw(); }));
    controls.appendChild(slider("ε", 0, 0.5, 0.01, state.eps, function (v) { state.eps = v; draw(); }));
    draw();
  }

  /** P2.2 — ε-ball, δ★ on the boundary, gradient = outward normal, tangent ⊥ gradient. */
  function vizFirstOrderMax(host) {
    host.appendChild(el("p", { class: "viz-title", text: "L₂ ball: δ★ on the boundary, ∇ℓ normal, tangent ⊥ ∇ℓ" }));
    var state = { gx: 3, gy: -4, eps: 0.8 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 300);
    host.appendChild(readout);

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var cx = 300, cy = 155;
      // One common px/unit scale ⇒ circle stays round and ⊥ stays ⊥ on screen.
      var sc = 100;
      var gnorm = Math.hypot(state.gx, state.gy) || 1;
      var ux = state.gx / gnorm, uy = state.gy / gnorm;
      var r = state.eps * sc;

      // Ball
      ctx.strokeStyle = "#6a655c";
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.stroke();
      label(ctx, "‖δ‖₂ ≤ ε", cx - 34, cy - r - 12, "#5c564c");

      // Canvas coords: math (x,y) → (cx + sc·x, cy − sc·y)
      var dx = cx + ux * r;
      var dy = cy - uy * r;
      // Unit radial in canvas (outward) and unit tangent in canvas
      var rx = ux, ry = -uy;
      var tx = -uy, ty = -ux; // = rotate radial by +90° in canvas

      // Short tangent segment (only touches at δ★ — avoid looking like a chord)
      var tLen = Math.min(70, r * 0.85);
      ctx.strokeStyle = "#7a3030";
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(dx - tx * tLen, dy - ty * tLen);
      ctx.lineTo(dx + tx * tLen, dy + ty * tLen);
      ctx.stroke();
      label(ctx, "tangent", dx + tx * tLen + 4, dy + ty * tLen - 4, "#7a3030");

      // Radius / gradient (center → δ★ → a bit past)
      arrow(ctx, cx, cy, dx + rx * 26, dy + ry * 26, "#1f4e79");
      label(ctx, "∇ℓ", dx + rx * 34 + 4, dy + ry * 34, "#1f4e79");

      // Right-angle mark between inward radial and +tangent
      var q = 14;
      var ix = -rx, iy = -ry;
      ctx.strokeStyle = "#1c1915";
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(dx + ix * q, dy + iy * q);
      ctx.lineTo(dx + ix * q + tx * q, dy + iy * q + ty * q);
      ctx.lineTo(dx + tx * q, dy + ty * q);
      ctx.stroke();

      // δ★ on the circle (draw last so it sits on both lines)
      ctx.fillStyle = "#7a3030";
      ctx.beginPath(); ctx.arc(dx, dy, 6, 0, Math.PI * 2); ctx.fill();
      label(ctx, "δ★", dx + 10, dy + 5, "#7a3030");

      ctx.fillStyle = "#1c1915";
      ctx.beginPath(); ctx.arc(cx, cy, 3.5, 0, Math.PI * 2); ctx.fill();

      // Sanity: |center−δ★| and radial·tangent
      var dist = Math.hypot(dx - cx, dy - cy);
      var orth = rx * tx + ry * ty;
      readout.textContent =
        "‖∇ℓ‖=" + gnorm.toFixed(2) +
        " · |δ★|=" + (dist / sc).toFixed(3) + " (ε=" + state.eps.toFixed(3) + ")" +
        " · radial·tangent=" + orth.toFixed(3) + " (0 ⇒ ⊥)" +
        " · max ∇ᵀδ = ε‖∇ℓ‖ = " + (state.eps * gnorm).toFixed(3);
    }

    controls.appendChild(slider("∇_x", -5, 5, 0.1, state.gx, function (v) { state.gx = v; draw(); }));
    controls.appendChild(slider("∇_y", -5, 5, 0.1, state.gy, function (v) { state.gy = v; draw(); }));
    controls.appendChild(slider("ε", 0.25, 1.4, 0.05, state.eps, function (v) { state.eps = v; draw(); }));
    draw();
  }

  function vizGradReg(host) {
    host.appendChild(el("p", { class: "viz-title", text: "AT proxy = ℓ + ε‖∇ℓ‖ (bar heights share one scale)" }));
    var state = { loss: 0.4, g: 2.0, eps: 0.2 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 220);
    host.appendChild(readout);

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var a = state.loss, b = state.eps * state.g, c = a + b;
      var maxV = Math.max(c * 1.15, 0.5);
      var base = 170, top = 30;
      function Hgt(v) { return ((v / maxV) * (base - top)); }
      function bar(x, v, color, lab) {
        var h = Hgt(v);
        ctx.fillStyle = color;
        ctx.fillRect(x, base - h, 70, h);
        label(ctx, lab, x + 8, base + 18);
        label(ctx, v.toFixed(2), x + 12, base - h - 8, color);
      }
      // axis
      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath(); ctx.moveTo(40, base); ctx.lineTo(600, base); ctx.stroke();
      bar(80, a, "#1f4e79", "ℓ");
      bar(200, b, "#8a5a12", "ε‖∇ℓ‖");
      bar(360, c, "#2f5d3a", "proxy");
      // stacked check mark: a+b equals c
      ctx.strokeStyle = "#2f5d3a";
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(80, base - Hgt(c));
      ctx.lineTo(430, base - Hgt(c));
      ctx.stroke();
      ctx.setLineDash([]);
      readout.textContent = "ℓ=" + a.toFixed(3) + " + ε‖∇ℓ‖=" + b.toFixed(3) + " = proxy " + c.toFixed(3);
    }

    controls.appendChild(slider("ℓ", 0, 1, 0.01, state.loss, function (v) { state.loss = v; draw(); }));
    controls.appendChild(slider("‖∇ℓ‖", 0, 5, 0.1, state.g, function (v) { state.g = v; draw(); }));
    controls.appendChild(slider("ε", 0, 0.5, 0.01, state.eps, function (v) { state.eps = v; draw(); }));
    draw();
  }

  function vizZooLoss(host) {
    host.appendChild(el("p", { class: "viz-title", text: "ZOO hinge: f = max{inner gap, −κ} on a gap axis" }));
    var state = { zt: 0, z2: 1.2, z3: -0.4, kappa: 0.5 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 220);
    host.appendChild(readout);

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var g2 = state.z2 - state.zt, g3 = state.z3 - state.zt;
      var inner = Math.max(g2, g3);
      var f = Math.max(inner, -state.kappa);
      var lo = -2.5, hi = 3.5, y = 120;
      var padL = 50, padR = 30;
      function X(v) { return padL + ((v - lo) / (hi - lo)) * (W - padL - padR); }

      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      label(ctx, "gap", W - 40, y + 18, "#5c564c");

      // −κ threshold
      ctx.strokeStyle = "#8a5a12";
      ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.moveTo(X(-state.kappa), 40); ctx.lineTo(X(-state.kappa), y + 20); ctx.stroke();
      ctx.setLineDash([]);
      label(ctx, "−κ", X(-state.kappa) - 10, 34, "#8a5a12");

      // rival gaps
      ctx.fillStyle = "#8a5a12";
      ctx.beginPath(); ctx.arc(X(g2), y, 6, 0, Math.PI * 2); ctx.fill();
      label(ctx, "z₂−z_t", X(g2) + 8, y - 12, "#8a5a12");
      ctx.beginPath(); ctx.arc(X(g3), y, 6, 0, Math.PI * 2); ctx.fill();
      label(ctx, "z₃−z_t", X(g3) + 8, y + 20, "#8a5a12");

      // f marker
      ctx.fillStyle = "#1f4e79";
      ctx.beginPath(); ctx.arc(X(f), y, 8, 0, Math.PI * 2); ctx.fill();
      label(ctx, "f=" + f.toFixed(2), X(f) - 10, y - 18, "#1f4e79");

      readout.textContent =
        "inner=" + inner.toFixed(2) + " · −κ=" + (-state.kappa).toFixed(2) +
        " · f=" + f.toFixed(2) +
        (f === -state.kappa ? " (saturated)" : " (active hinge)");
    }

    controls.appendChild(slider("z_t", -2, 2, 0.1, state.zt, function (v) { state.zt = v; draw(); }));
    controls.appendChild(slider("z₂", -2, 3, 0.1, state.z2, function (v) { state.z2 = v; draw(); }));
    controls.appendChild(slider("z₃", -2, 3, 0.1, state.z3, function (v) { state.z3 = v; draw(); }));
    controls.appendChild(slider("κ", 0, 2, 0.1, state.kappa, function (v) { state.kappa = v; draw(); }));
    draw();
  }

  /** P3.2i — curved φ, true tangent at 0, secant through ±h. */
  function vizTaylorFd(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Central difference: secant through ±h vs true tangent at 0" }));
    var state = { h: 1.0 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 300);
    host.appendChild(readout);

    // φ(s)=s + s³/6: clear cubic bend; central ĝ = 1 + h²/6, so err = h²/6 exactly.
    function phi(s) { return s + (s * s * s) / 6; }
    function dphi(s) { return 1 + (s * s) / 2; }

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var h = state.h;
      // Equal px/unit so slope-1 is 45° and tangency is visually obvious.
      var cx = W / 2, cy = H / 2, sc = 78;
      function X(s) { return cx + s * sc; }
      function Y(v) { return cy - v * sc; }

      // Axes
      ctx.strokeStyle = "#ddd4c6";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(40, cy); ctx.lineTo(W - 20, cy);
      ctx.moveTo(cx, 16); ctx.lineTo(cx, H - 20);
      ctx.stroke();

      // Curve
      ctx.strokeStyle = "#1f4e79";
      ctx.lineWidth = 3;
      ctx.beginPath();
      for (var i = 0; i <= 240; i++) {
        var s = -1.7 + 3.4 * i / 240;
        var x = X(s), y = Y(phi(s));
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      label(ctx, "φ(s)=s+s³/6", X(1.15), Y(phi(1.15)) - 12, "#1f4e79");

      // Tangent at 0: y = s (slope 1), solid green
      var g0 = dphi(0);
      var span = 1.25;
      ctx.strokeStyle = "#2f5d3a";
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(X(-span), Y(g0 * (-span)));
      ctx.lineTo(X(span), Y(g0 * span));
      ctx.stroke();
      label(ctx, "tangent φ'(0)=1", X(-1.55), Y(-1.15) - 10, "#2f5d3a");

      // Secant through ±h (also through 0 for this odd φ), dashed red, steeper
      var pL = phi(-h), pR = phi(h);
      var ghat = (pR - pL) / (2 * h);
      ctx.strokeStyle = "#7a3030";
      ctx.lineWidth = 2.5;
      ctx.setLineDash([7, 5]);
      ctx.beginPath();
      ctx.moveTo(X(-h * 1.2), Y(ghat * (-h * 1.2)));
      ctx.lineTo(X(h * 1.2), Y(ghat * (h * 1.2)));
      ctx.stroke();
      ctx.setLineDash([]);
      label(ctx, "secant ĝ=" + ghat.toFixed(3), X(h * 0.7) + 8, Y(ghat * h * 0.7) + 20, "#7a3030");

      function dot(s, color) {
        ctx.fillStyle = color;
        ctx.beginPath(); ctx.arc(X(s), Y(phi(s)), 6, 0, Math.PI * 2); ctx.fill();
      }
      dot(-h, "#8a5a12");
      dot(h, "#8a5a12");
      // Hollow ring at the contact point so the green tangent stays visible through it
      ctx.strokeStyle = "#1c1915";
      ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.arc(X(0), Y(0), 7, 0, Math.PI * 2); ctx.stroke();
      label(ctx, "−h", X(-h) - 16, Y(pL) + 20, "#8a5a12");
      label(ctx, "+h", X(h) + 8, Y(pR) + 20, "#8a5a12");
      label(ctx, "contact", X(0) + 10, Y(0) - 10, "#1c1915");

      var err = Math.abs(ghat - g0);
      var theory = h * h / 6;
      readout.textContent =
        "φ'(0)=" + g0.toFixed(4) + " · ĝ=1+h²/6=" + ghat.toFixed(4) +
        " · |err|=" + err.toFixed(4) + " (theory h²/6=" + theory.toFixed(4) + ")" +
        " · equal scale: tangent is 45°; curve peels away from it";
    }

    controls.appendChild(slider("h", 0.25, 1.5, 0.01, state.h, function (v) { state.h = v; draw(); }));
    draw();
  }

  /** P3.2ii — stencil on a curve + Bh²/6 readout (not meaningless bars). */
  function vizCentralDiff(host) {
    host.appendChild(el("p", { class: "viz-title", text: "ZOO stencil: samples at ±h e_i; error bound B h²/6" }));
    var state = { h: 0.35, B: 12, d: 50 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 260);
    host.appendChild(readout);

    function f(s) { return Math.cos(s) + 0.1 * s * s; } // f''' bounded

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var h = state.h;
      var xMin = -1.4, xMax = 1.4;
      var padL = 40, padR = 200, padT = 20, padB = 28;
      var ys = [];
      for (var i = 0; i <= 160; i++) ys.push(f(xMin + (xMax - xMin) * i / 160));
      var yMin = Math.min.apply(null, ys) - 0.2, yMax = Math.max.apply(null, ys) + 0.2;
      function X(s) { return padL + ((s - xMin) / (xMax - xMin)) * (W - padL - padR); }
      function Y(v) { return padT + (1 - (v - yMin) / (yMax - yMin)) * (H - padT - padB); }

      ctx.strokeStyle = "#1f4e79";
      ctx.lineWidth = 2;
      ctx.beginPath();
      for (i = 0; i <= 160; i++) {
        var s = xMin + (xMax - xMin) * i / 160;
        var x = X(s), y = Y(f(s));
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // Stencil points
      [[-h, "#8a5a12"], [0, "#1c1915"], [h, "#8a5a12"]].forEach(function (p) {
        ctx.fillStyle = p[1];
        ctx.beginPath(); ctx.arc(X(p[0]), Y(f(p[0])), 6, 0, Math.PI * 2); ctx.fill();
      });
      // brackets
      ctx.strokeStyle = "#7a3030";
      ctx.beginPath();
      ctx.moveTo(X(-h), Y(f(-h)) + 14);
      ctx.lineTo(X(h), Y(f(h)) + 14);
      ctx.stroke();
      label(ctx, "2h", (X(-h) + X(h)) / 2 - 8, Y(f(0)) + 32, "#7a3030");

      var err = state.B * h * h / 6;
      var queries = 2 * state.d;
      label(ctx, "bound B h²/6 = " + err.toFixed(4), W - 190, 50, "#7a3030");
      label(ctx, "queries 2d = " + queries, W - 190, 72, "#1f4e79");
      // small bar for error magnitude
      ctx.fillStyle = "#7a3030";
      ctx.fillRect(W - 190, 90, Math.min(160, err * 400), 14);
      ctx.fillStyle = "#1f4e79";
      ctx.fillRect(W - 190, 120, Math.min(160, queries / 10), 14);
      label(ctx, "error bound", W - 190, 114, "#5c564c");
      label(ctx, "query cost", W - 190, 144, "#5c564c");

      readout.textContent = "h=" + h.toFixed(3) + " · |ĝ−∂f| ≤ B h²/6 = " + err.toFixed(5) + " · full ∇ needs 2d=" + queries + " queries";
    }

    controls.appendChild(slider("h", 0.05, 0.8, 0.01, state.h, function (v) { state.h = v; draw(); }));
    controls.appendChild(slider("B", 1, 40, 1, state.B, function (v) { state.B = v; draw(); }));
    controls.appendChild(slider("d", 2, 200, 1, state.d, function (v) { state.d = v; draw(); }));
    draw();
  }

  /** P3.3 — kink with left/right supporting slopes (one-sided tangents) + central secant. */
  function vizKinkExample(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Kink at 0: left/right one-sided slopes vs central secant" }));
    var state = { h: 0.45 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 280);
    host.appendChild(readout);

    function f(x) { return Math.max(1 + x, 1 - 2 * x); }

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var h = state.h;
      var xMin = -1.3, xMax = 1.3;
      var padL = 40, padR = 24, padT = 24, padB = 32;
      var yMin = 0.2, yMax = 3.2;
      function X(s) { return padL + ((s - xMin) / (xMax - xMin)) * (W - padL - padR); }
      function Y(v) { return padT + (1 - (v - yMin) / (yMax - yMin)) * (H - padT - padB); }

      // Piecewise f
      ctx.strokeStyle = "#1f4e79";
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(X(xMin), Y(f(xMin)));
      ctx.lineTo(X(0), Y(f(0)));
      ctx.lineTo(X(xMax), Y(f(xMax)));
      ctx.stroke();

      // Left one-sided tangent (slope −2) extended a bit past 0 as dashed
      ctx.strokeStyle = "#8a5a12";
      ctx.setLineDash([5, 4]);
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(X(-1.1), Y(1 - 2 * (-1.1)));
      ctx.lineTo(X(0.35), Y(1 - 2 * 0.35));
      ctx.stroke();
      // Right one-sided tangent (slope +1)
      ctx.strokeStyle = "#2f5d3a";
      ctx.beginPath();
      ctx.moveTo(X(-0.35), Y(1 + (-0.35)));
      ctx.lineTo(X(1.1), Y(1 + 1.1));
      ctx.stroke();
      ctx.setLineDash([]);
      label(ctx, "left slope −2", X(-1.05), Y(f(-1.05)) - 12, "#8a5a12");
      label(ctx, "right slope +1", X(0.7), Y(f(0.7)) - 12, "#2f5d3a");

      // Central secant through ±h
      var ghat = (f(h) - f(-h)) / (2 * h);
      ctx.strokeStyle = "#7a3030";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(X(-h), Y(f(-h)));
      ctx.lineTo(X(h), Y(f(h)));
      ctx.stroke();
      label(ctx, "central secant", X(0) - 30, Y((f(h) + f(-h)) / 2) + 22, "#7a3030");

      [[-h, "#8a5a12"], [0, "#1c1915"], [h, "#8a5a12"]].forEach(function (p) {
        ctx.fillStyle = p[1];
        ctx.beginPath(); ctx.arc(X(p[0]), Y(f(p[0])), 6, 0, Math.PI * 2); ctx.fill();
      });

      var left = -2, right = 1;
      readout.textContent =
        "left f'_−=" + left + " · right f'_+=" + right +
        " · central ĝ=" + ghat.toFixed(3) +
        " (= average of one-sided slopes when samples stay on each ray)";
    }

    controls.appendChild(slider("h", 0.1, 1.0, 0.01, state.h, function (v) { state.h = v; draw(); }));
    draw();
  }

  /** P4.1 — fixed axes; cloud and 1-σ circle both scale with σ. */
  function vizNesLogpi(host) {
    host.appendChild(el("p", { class: "viz-title", text: "NES cloud w=x+σξ with 1-σ circle (both scale with σ)" }));
    var state = { sigma: 0.6 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 300);
    host.appendChild(readout);
    var pts = [];
    function gauss() {
      var u = 1 - Math.random(), v = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    }
    function resample() {
      pts = [];
      for (var i = 0; i < 80; i++) pts.push([gauss(), gauss()]);
    }
    resample();

    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var cx = 320, cy = 150, sc = 70; // px per unit — FIXED so σ changes size
      var lim = 2.4;
      // axes
      ctx.strokeStyle = "#ddd4c6";
      ctx.beginPath();
      ctx.moveTo(cx - lim * sc, cy); ctx.lineTo(cx + lim * sc, cy);
      ctx.moveTo(cx, cy - lim * sc); ctx.lineTo(cx, cy + lim * sc);
      ctx.stroke();

      // 1-σ circle of radius σ
      ctx.strokeStyle = "#8a5a12";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(cx, cy, state.sigma * sc, 0, Math.PI * 2);
      ctx.stroke();
      label(ctx, "1-σ", cx + state.sigma * sc * 0.7, cy - state.sigma * sc * 0.7 - 6, "#8a5a12");

      pts.forEach(function (p) {
        ctx.fillStyle = "rgba(31,78,121,0.55)";
        ctx.beginPath();
        ctx.arc(cx + p[0] * state.sigma * sc, cy - p[1] * state.sigma * sc, 3, 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.fillStyle = "#1c1915";
      ctx.beginPath(); ctx.arc(cx, cy, 4, 0, Math.PI * 2); ctx.fill();
      label(ctx, "x", cx + 8, cy - 8);

      readout.textContent = "σ=" + state.sigma.toFixed(2) + " · points are x+σξ · circle radius = σ · ∇_x log π = ξ/σ";
    }

    controls.appendChild(slider("σ", 0.2, 1.5, 0.05, state.sigma, function (v) { state.sigma = v; draw(); }));
    var btn = el("button", { type: "button", text: "Resample ξ" });
    btn.addEventListener("click", function () { resample(); draw(); });
    controls.appendChild(btn);
    draw();
  }

  function vizNesGrad(host) {
    host.appendChild(el("p", { class: "viz-title", text: "Monte-Carlo NES on S(w)=w₁: ĝ → (1,0)" }));
    var state = { n: 200, sigma: 0.5 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 220);
    host.appendChild(readout);
    function gauss() {
      var u = 1 - Math.random(), v = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    }
    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var acc = [0, 0];
      for (var i = 0; i < state.n; i++) {
        var xi0 = gauss(), xi1 = gauss();
        var S = state.sigma * xi0;
        acc[0] += S * xi0 / state.sigma;
        acc[1] += S * xi1 / state.sigma;
      }
      var g0 = acc[0] / state.n, g1 = acc[1] / state.n;
      var base = 170, sc = 50;
      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath(); ctx.moveTo(40, base); ctx.lineTo(600, base); ctx.stroke();
      // true targets
      ctx.strokeStyle = "#2f5d3a";
      ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(100, base - 1 * sc); ctx.lineTo(200, base - 1 * sc); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(280, base); ctx.lineTo(380, base); ctx.stroke();
      ctx.setLineDash([]);
      label(ctx, "true 1", 210, base - 1 * sc + 4, "#2f5d3a");
      label(ctx, "true 0", 390, base - 4, "#2f5d3a");

      function bar(x, v, color, lab) {
        ctx.fillStyle = color;
        var h = v * sc;
        if (h >= 0) ctx.fillRect(x, base - h, 50, h);
        else ctx.fillRect(x, base, 50, -h);
        label(ctx, lab, x + 4, base + 18);
        label(ctx, v.toFixed(2), x + 4, base - h - 8, color);
      }
      bar(120, g0, "#1f4e79", "ĝ₁");
      bar(300, g1, "#8a5a12", "ĝ₂");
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
    host.appendChild(el("p", { class: "viz-title", text: "Antithetic ±ξ pairs (fixed axes; σ scales length)" }));
    var state = { m: 24, sigma: 0.7 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 280);
    host.appendChild(readout);
    var pairs = [];
    function gauss() {
      var u = 1 - Math.random(), v = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    }
    function resample() {
      pairs = [];
      for (var i = 0; i < 80; i++) pairs.push([gauss(), gauss()]);
    }
    resample();
    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var cx = 320, cy = 140, sc = 70;
      ctx.strokeStyle = "#ddd4c6";
      ctx.beginPath();
      ctx.moveTo(cx - 2.2 * sc, cy); ctx.lineTo(cx + 2.2 * sc, cy);
      ctx.moveTo(cx, cy - 2.2 * sc); ctx.lineTo(cx, cy + 2.2 * sc);
      ctx.stroke();
      ctx.fillStyle = "#1c1915";
      ctx.beginPath(); ctx.arc(cx, cy, 3, 0, Math.PI * 2); ctx.fill();
      for (var i = 0; i < Math.min(state.m, pairs.length); i++) {
        var x = pairs[i][0] * state.sigma * sc;
        var y = pairs[i][1] * state.sigma * sc;
        ctx.strokeStyle = "rgba(122,48,48,0.4)";
        ctx.beginPath();
        ctx.moveTo(cx + x, cy - y);
        ctx.lineTo(cx - x, cy + y);
        ctx.stroke();
        ctx.fillStyle = "#1f4e79";
        ctx.beginPath(); ctx.arc(cx + x, cy - y, 3.5, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#8a5a12";
        ctx.beginPath(); ctx.arc(cx - x, cy + y, 3.5, 0, Math.PI * 2); ctx.fill();
      }
      readout.textContent = "m=" + state.m + " pairs → n=2m=" + (2 * state.m) + " queries · each segment joins ξ and −ξ";
    }
    controls.appendChild(slider("m pairs", 4, 60, 1, state.m, function (v) { state.m = v; draw(); }));
    controls.appendChild(slider("σ", 0.2, 1.5, 0.05, state.sigma, function (v) { state.sigma = v; draw(); }));
    var btn = el("button", { type: "button", text: "Resample" });
    btn.addEventListener("click", function () { resample(); draw(); });
    controls.appendChild(btn);
    draw();
  }

  function vizW1CubedMean(host) {
    host.appendChild(el("p", { class: "viz-title", text: "S(w)=w₁³ antithetic pair terms (histogram of Z)" }));
    var state = { m: 400, sigma: 0.5 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 240);
    host.appendChild(readout);
    function gauss() {
      var u = 1 - Math.random(), v = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    }
    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var Zs = [];
      for (var i = 0; i < state.m; i++) {
        var v = gauss();
        var Z = (Math.pow(state.sigma * v, 3) * v - Math.pow(-state.sigma * v, 3) * (-v)) / (2 * state.sigma);
        Zs.push(Z);
      }
      var mean = Zs.reduce(function (a, b) { return a + b; }, 0) / state.m;
      // histogram
      var bins = 24, counts = new Array(bins).fill(0);
      var lo = -2, hi = 2;
      Zs.forEach(function (z) {
        var t = Math.max(0, Math.min(bins - 1, Math.floor((z - lo) / (hi - lo) * bins)));
        counts[t]++;
      });
      var maxC = Math.max.apply(null, counts) || 1;
      var base = 190, left = 40, bw = (W - 80) / bins;
      counts.forEach(function (c, i) {
        var h = (c / maxC) * 140;
        ctx.fillStyle = "#1f4e79";
        ctx.fillRect(left + i * bw, base - h, bw - 1, h);
      });
      ctx.strokeStyle = "#7a3030";
      ctx.beginPath();
      var x0 = left + ((0 - lo) / (hi - lo)) * (W - 80);
      ctx.moveTo(x0, 40); ctx.lineTo(x0, base); ctx.stroke();
      label(ctx, "0", x0 + 4, base + 16, "#7a3030");
      readout.textContent = "mean Z≈" + mean.toFixed(4) + " · ∇S(0)=0 · antithetic cubic pair centered at 0";
    }
    controls.appendChild(slider("m", 50, 2000, 50, state.m, function (v) { state.m = v; draw(); }));
    controls.appendChild(slider("σ", 0.2, 1.2, 0.05, state.sigma, function (v) { state.sigma = v; draw(); }));
    var btn = el("button", { type: "button", text: "Resample" });
    btn.addEventListener("click", draw);
    controls.appendChild(btn);
    draw();
  }

  function vizW1CubedMse(host) {
    host.appendChild(el("p", { class: "viz-title", text: "MSE scale σ⁴(15+3(d−1))/n vs n (curve, not a lone bar)" }));
    var state = { n: 200, d: 20, sigma: 0.5 };
    var controls = el("div", { class: "viz-controls" });
    var readout = el("div", { class: "viz-readout" });
    host.appendChild(controls);
    var C = setupCanvas(host, 640, 240);
    host.appendChild(readout);
    function scale(n, d, s) { return Math.pow(s, 4) * (15 + 3 * (d - 1)) / n; }
    function draw() {
      var ctx = C.ctx, W = C.W, H = C.H;
      clear(ctx, W, H);
      var padL = 50, padR = 30, padT = 20, padB = 36;
      var nMin = 40, nMax = 2000;
      var vals = [];
      for (var i = 0; i <= 80; i++) {
        var n = nMin + (nMax - nMin) * i / 80;
        vals.push(scale(n, state.d, state.sigma));
      }
      var yMax = Math.max.apply(null, vals) * 1.1;
      function X(n) { return padL + ((n - nMin) / (nMax - nMin)) * (W - padL - padR); }
      function Y(v) { return padT + (1 - v / yMax) * (H - padT - padB); }
      ctx.strokeStyle = "#c9c2b4";
      ctx.beginPath();
      ctx.moveTo(padL, H - padB); ctx.lineTo(W - padR, H - padB);
      ctx.moveTo(padL, padT); ctx.lineTo(padL, H - padB);
      ctx.stroke();
      label(ctx, "n", W - 40, H - 14, "#5c564c");
      label(ctx, "MSE scale", 8, padT + 8, "#5c564c");

      ctx.strokeStyle = "#1f4e79";
      ctx.lineWidth = 2;
      ctx.beginPath();
      for (i = 0; i <= 80; i++) {
        n = nMin + (nMax - nMin) * i / 80;
        var x = X(n), y = Y(scale(n, state.d, state.sigma));
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      var cur = scale(state.n, state.d, state.sigma);
      ctx.fillStyle = "#7a3030";
      ctx.beginPath(); ctx.arc(X(state.n), Y(cur), 6, 0, Math.PI * 2); ctx.fill();
      label(ctx, "current", X(state.n) + 8, Y(cur) - 8, "#7a3030");
      readout.textContent = "n=" + state.n + " d=" + state.d + " σ=" + state.sigma.toFixed(2) + " → scale≈" + cur.toFixed(4);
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
