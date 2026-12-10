/* BINARIO — script condiviso */
(function () {
  var root = document.documentElement;

  /* menu mobile */
  var toggle = document.querySelector(".nav-toggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var open = document.body.classList.toggle("nav-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.querySelectorAll(".nav a").forEach(function (a) {
      a.addEventListener("click", function () {
        document.body.classList.remove("nav-open");
        toggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  /* barra di navigazione piena dopo lo scroll */
  var head = document.querySelector(".site-head");
  if (head && !head.classList.contains("always-solid")) {
    var onScroll = function () { head.classList.toggle("is-solid", window.scrollY > 24); };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* comparsa al passaggio */
  var els = document.querySelectorAll(".rv");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    els.forEach(function (el) { io.observe(el); });
  } else {
    els.forEach(function (el) { el.classList.add("in"); });
  }

  /* orologio del tabellone */
  var clock = document.querySelector("[data-clock]");
  if (clock) {
    var tick = function () {
      var d = new Date();
      clock.textContent = String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
    };
    tick();
    setInterval(tick, 10000);
  }

  /* tabellone: le date passate scivolano da "Partenze" ad "Arrivi" da sole */
  var dep = document.querySelector("#partenze tbody");
  var arr = document.querySelector("#arrivi tbody");
  if (dep && arr) {
    var today = new Date(); today.setHours(0, 0, 0, 0);
    var rows = Array.prototype.slice.call(dep.querySelectorAll("tr[data-date]"));
    rows.sort(function (a, b) { return a.dataset.date < b.dataset.date ? -1 : 1; });
    rows.forEach(function (tr) {
      var d = new Date(tr.dataset.date + "T00:00");
      if (d < today) { arr.insertBefore(tr, arr.firstChild); }
      else { dep.appendChild(tr); }
    });
    var empty = dep.querySelector(".empty");
    if (empty) empty.hidden = dep.querySelectorAll("tr[data-date]").length > 0;
  }

  /* strumenti della pagina testo: dimensione, modalità palco, stampa */
  var lyrics = document.querySelector(".lyrics");
  if (lyrics) {
    var KEY = "binario-testi";
    var prefs = { size: 1.28, stage: false };
    try { prefs = Object.assign(prefs, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) {}
    var stageBtn = document.querySelector("[data-tool=stage]");
    var apply = function () {
      lyrics.style.setProperty("--ls", prefs.size + "rem");
      document.body.classList.toggle("stage", !!prefs.stage);
      if (stageBtn) stageBtn.setAttribute("aria-pressed", prefs.stage ? "true" : "false");
      try { localStorage.setItem(KEY, JSON.stringify(prefs)); } catch (e) {}
    };
    document.querySelectorAll("[data-tool]").forEach(function (b) {
      b.addEventListener("click", function () {
        var t = b.getAttribute("data-tool");
        if (t === "minus") prefs.size = Math.max(.95, +(prefs.size - .15).toFixed(2));
        if (t === "plus") prefs.size = Math.min(3, +(prefs.size + .15).toFixed(2));
        if (t === "stage") { prefs.stage = !prefs.stage; prefs.size = prefs.stage ? Math.max(prefs.size, 1.9) : 1.28; }
        if (t === "print") { window.print(); return; }
        apply();
      });
    });
    apply();
  }

  /* email composta via script, per non lasciarla in chiaro agli spammer */
  document.querySelectorAll("[data-mail]").forEach(function (a) {
    var p = a.getAttribute("data-mail").split("|"), m = p[0] + "@" + p[1];
    a.href = "mailto:" + m; a.textContent = m;
  });
})();
