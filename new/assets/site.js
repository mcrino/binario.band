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

  /* ===== TABELLONE ===== */
  var depRows = document.querySelector("#partenze .rows");
  var arrRows = document.querySelector("#arrivi .rows");
  var boards = document.querySelectorAll("[data-board]");
  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* stile scelto dall'indirizzo: ?tabellone=led oppure ?tabellone=solari */
  var styleParam = (location.search.match(/[?&]tabellone=(led|solari)/) || [])[1];
  if (styleParam) boards.forEach(function (b) {
    b.classList.remove("board--led", "board--solari");
    b.classList.add("board--" + styleParam);
  });

  /* le date passate scivolano da "Partenze" ad "Arrivi"; le note si aggiornano da sole */
  if (depRows && arrRows) {
    var today = new Date(); today.setHours(0, 0, 0, 0);
    var setNote = function (row, txt) { var n = row.querySelector("[data-note]"); if (n) n.textContent = txt; };
    var rows = Array.prototype.slice.call(depRows.querySelectorAll(".row[data-date]"));
    rows.sort(function (a, b) { return a.dataset.date < b.dataset.date ? -1 : 1; });
    rows.forEach(function (row) {
      var days = Math.round((new Date(row.dataset.date + "T00:00") - today) / 86400000);
      if (days < 0) { arrRows.insertBefore(row, arrRows.firstChild); setNote(row, "SUONATO"); return; }
      depRows.appendChild(row);
      if (days === 0) { setNote(row, "STASERA"); row.classList.add("is-departing"); }
      else if (days <= 7) { setNote(row, "IN PARTENZA"); row.classList.add("is-departing"); }
      else setNote(row, "IN ORARIO");
    });
    var empty = depRows.querySelector(".row--empty");
    if (empty) {
      empty.hidden = depRows.querySelectorAll(".row[data-date]").length > 0;
      depRows.appendChild(empty);
    }
  }

  /* palette: ogni carattere diventa una casella */
  var CHARS = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.:-";
  var buildFlaps = function (el) {
    var w = +el.getAttribute("data-w") || 0;
    var txt = el.textContent.replace(/\s+/g, " ").trim().toUpperCase()
      .replace(/[ÀÁ]/g, "A").replace(/[ÈÉ]/g, "E").replace(/[ÌÍ]/g, "I").replace(/[ÒÓ]/g, "O").replace(/[ÙÚ]/g, "U");
    if (w) txt = el.getAttribute("data-align") === "right" ? txt.padStart(w).slice(-w) : txt.padEnd(w).slice(0, w);
    el.setAttribute("aria-hidden", "true");
    el.textContent = "";
    el._cells = [];
    var words = w ? [txt] : txt.split(" ");
    words.forEach(function (word, wi) {
      var g = document.createElement("span"); g.className = "w";
      word.split("").forEach(function (ch) {
        var f = document.createElement("span"); f.className = "f" + (ch === " " ? " sp" : "");
        var b = document.createElement("b"); b.textContent = calm ? ch : " ";
        f.appendChild(b); g.appendChild(f);
        el._cells.push({ f: f, b: b, to: ch });
      });
      el.appendChild(g);
      if (!w && wi < words.length - 1) {       // spazio tra parole: casella vuota, qui si può andare a capo
        var sp = document.createElement("span"); sp.className = "w";
        var f2 = document.createElement("span"); f2.className = "f sp"; f2.appendChild(document.createElement("b"));
        sp.appendChild(f2); el.appendChild(sp);
      }
    });
  };
  var flipTo = function (cell, ch, steps, delay, led) {
    var n = led ? 0 : steps;
    var step = function () {
      var c = n > 0 ? CHARS.charAt(Math.floor(Math.random() * CHARS.length)) : ch;
      cell.b.textContent = c;
      cell.f.classList.remove("flip"); void cell.f.offsetWidth; cell.f.classList.add("flip");
      if (n-- > 0) setTimeout(step, 60);
    };
    setTimeout(step, delay);
  };
  var animate = function (el, led) {
    el._cells.forEach(function (c, i) {
      if (c.to === " ") { c.b.textContent = " "; return; }
      flipTo(c, c.to, 3 + Math.floor(Math.random() * 9), (led ? i * 45 : i * 28) + Math.random() * 120, led);
    });
  };

  boards.forEach(function (board) {
    var flaps = board.querySelectorAll(".flaps:not([data-clock])");
    flaps.forEach(buildFlaps);
    if (calm) return;
    var led = board.classList.contains("board--led");
    var go = function () { flaps.forEach(function (el) { animate(el, led); }); };
    if ("IntersectionObserver" in window) {
      var o = new IntersectionObserver(function (en) {
        if (en[0].isIntersecting) { go(); o.disconnect(); }
      }, { threshold: .25 });
      o.observe(board);
    } else go();
  });

  /* orologio a palette: gira solo la cifra che cambia */
  var clock = document.querySelector("[data-clock]");
  if (clock) {
    buildFlaps(clock);
    var led = !!clock.closest(".board--led");
    var tick = function () {
      var d = new Date();
      var t = String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
      clock._cells.forEach(function (c, i) {
        var ch = t.charAt(i);
        if (c.b.textContent !== ch) {
          if (calm) c.b.textContent = ch; else flipTo(c, ch, 2 + Math.floor(Math.random() * 4), i * 80, led);
        }
      });
    };
    tick();
    setInterval(tick, 5000);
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
