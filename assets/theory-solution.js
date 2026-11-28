/**
 * Reusable theory-homework helpers:
 * - concept drawer from <template id="concept-ID"> or THEORY_CONCEPTS
 * - expand/collapse controls for details.fold
 */
(function () {
  function ensureDrawer() {
    let backdrop = document.querySelector(".concept-backdrop");
    let drawer = document.querySelector(".concept-drawer");
    if (!backdrop) {
      backdrop = document.createElement("div");
      backdrop.className = "concept-backdrop";
      backdrop.addEventListener("click", close);
      document.body.appendChild(backdrop);
    }
    if (!drawer) {
      drawer = document.createElement("aside");
      drawer.className = "concept-drawer";
      drawer.setAttribute("aria-live", "polite");
      drawer.innerHTML =
        '<header><div><div class="tag-slot"></div><h2></h2></div>' +
        '<button type="button" class="close" aria-label="Close">Close</button></header>' +
        '<div class="body"></div>';
      drawer.querySelector(".close").addEventListener("click", close);
      document.body.appendChild(drawer);
    }
    return { backdrop, drawer };
  }

  function typeset(el) {
    if (window.MathJax && MathJax.typesetPromise) {
      return MathJax.typesetPromise([el]).catch(function () {});
    }
    return Promise.resolve();
  }

  function resolve(id) {
    const tpl = document.getElementById("concept-" + id);
    if (tpl && tpl.tagName === "TEMPLATE") {
      return {
        title: tpl.dataset.title || id,
        tag: tpl.dataset.tag || "Concept",
        html: tpl.innerHTML
      };
    }
    const concepts = window.THEORY_CONCEPTS || {};
    return concepts[id] || null;
  }

  function open(id) {
    const item = resolve(id);
    const { backdrop, drawer } = ensureDrawer();
    const title = drawer.querySelector("h2");
    const body = drawer.querySelector(".body");
    const tagSlot = drawer.querySelector(".tag-slot");

    if (!item) {
      title.textContent = id;
      tagSlot.innerHTML = '<span class="tag">Missing concept</span>';
      body.innerHTML =
        "<p>No teaching block for <code>" +
        id +
        "</code>. Add <code>&lt;template id=\"concept-" +
        id +
        "\"&gt;</code>.</p>";
    } else {
      title.textContent = item.title || id;
      tagSlot.innerHTML = '<span class="tag">' + (item.tag || "Concept") + "</span>";
      body.innerHTML = item.html || "";
    }

    drawer.classList.add("open");
    backdrop.classList.add("open");
    typeset(body);
  }

  function close() {
    const backdrop = document.querySelector(".concept-backdrop");
    const drawer = document.querySelector(".concept-drawer");
    if (drawer) drawer.classList.remove("open");
    if (backdrop) backdrop.classList.remove("open");
  }

  function setFolds(selector, open) {
    document.querySelectorAll(selector).forEach(function (el) {
      el.open = open;
    });
  }

  function ensureToolbar() {
    if (document.querySelector(".fold-toolbar")) return;
    const host =
      document.querySelector(".meta-bar") ||
      document.querySelector(".toc") ||
      document.querySelector(".wrap");
    if (!host) return;
    const bar = document.createElement("div");
    bar.className = "fold-toolbar";
    bar.setAttribute("role", "toolbar");
    bar.innerHTML =
      '<button type="button" data-fold="expand-q">Expand questions</button>' +
      '<button type="button" data-fold="collapse-q">Collapse questions</button>' +
      '<button type="button" data-fold="expand-a">Expand answers</button>' +
      '<button type="button" data-fold="collapse-a">Collapse answers</button>' +
      '<button type="button" data-fold="expand-all">Expand all</button>' +
      '<button type="button" data-fold="collapse-all">Collapse all</button>';
    if (host.classList.contains("meta-bar") || host.classList.contains("toc")) {
      host.insertAdjacentElement("afterend", bar);
    } else {
      host.insertBefore(bar, host.firstChild);
    }
    bar.addEventListener("click", function (e) {
      const btn = e.target.closest("button[data-fold]");
      if (!btn) return;
      const action = btn.getAttribute("data-fold");
      if (action === "expand-q") setFolds("details.question-fold", true);
      if (action === "collapse-q") setFolds("details.question-fold", false);
      if (action === "expand-a") setFolds("details.solution-fold", true);
      if (action === "collapse-a") setFolds("details.solution-fold", false);
      if (action === "expand-all") setFolds("details.fold", true);
      if (action === "collapse-all") setFolds("details.fold", false);
    });
  }

  document.addEventListener("click", function (e) {
    const link = e.target.closest("a.concept");
    if (!link) return;
    e.preventDefault();
    const id =
      link.getAttribute("data-concept") ||
      (link.getAttribute("href") || "").replace(/^#concept-/, "");
    if (id) open(id);
  });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") close();
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", ensureToolbar);
  } else {
    ensureToolbar();
  }

  window.TheoryHW = {
    openConcept: open,
    closeConcept: close,
    expandQuestions: function () { setFolds("details.question-fold", true); },
    collapseQuestions: function () { setFolds("details.question-fold", false); },
    expandAnswers: function () { setFolds("details.solution-fold", true); },
    collapseAnswers: function () { setFolds("details.solution-fold", false); }
  };
})();
