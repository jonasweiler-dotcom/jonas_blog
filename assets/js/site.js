/*
 * site.js — Bedienelemente des Themes "Signal"
 *
 * Enthaelt fuenf unabhaengige Bausteine. Faellt einer aus, laufen die
 * anderen weiter; jede Funktion prueft zuerst, ob es ihre Elemente
 * ueberhaupt gibt.
 *
 *   1. Farbschema      hell/dunkel umschalten und merken
 *   2. Navigation      Menue auf schmalen Geraeten, Schatten beim Scrollen
 *   3. Lesefortschritt Balken am oberen Rand
 *   4. Einblenden      Elemente erscheinen beim Hereinscrollen
 *   5. Filter + TOC    Kategoriefilter der Startseite, Inhaltsverzeichnis
 *
 * Bewusst ohne Framework und ohne Build-Schritt: die Seite liegt auf
 * GitHub Pages und soll genau so ausgeliefert werden, wie sie hier steht.
 */
(function () {
  "use strict";

  var root = document.documentElement;
  var STORAGE_KEY = "jb-theme";
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ----------------------------------------------------------------------
     1. Farbschema
     Die erste Festlegung passiert bereits inline in head.html, damit beim
     Laden nichts aufblitzt. Hier haengt nur noch der Schalter dran.
     -------------------------------------------------------------------- */
  function initTheme() {
    var toggle = document.querySelector("[data-theme-toggle]");
    if (!toggle) return;

    function apply(theme) {
      root.setAttribute("data-theme", theme);
      toggle.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
      toggle.setAttribute(
        "aria-label",
        theme === "dark" ? "Zum hellen Farbschema wechseln" : "Zum dunklen Farbschema wechseln"
      );
      // Die Browserleiste auf Mobilgeraeten mitfaerben.
      var meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.setAttribute("content", theme === "dark" ? "#080c14" : "#f5f7fa");
    }

    apply(root.getAttribute("data-theme") || "light");

    toggle.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      apply(next);
      try { localStorage.setItem(STORAGE_KEY, next); } catch (e) { /* Privatmodus */ }
    });
  }

  /* ----------------------------------------------------------------------
     2. Navigation
     -------------------------------------------------------------------- */
  function initNav() {
    var toggle = document.querySelector("[data-nav-toggle]");
    var nav = document.querySelector("[data-nav]");
    var header = document.querySelector(".site-header");

    if (toggle && nav) {
      toggle.addEventListener("click", function () {
        var open = nav.classList.toggle("is-open");
        toggle.setAttribute("aria-expanded", open ? "true" : "false");
      });

      // Nach einem Klick auf einen Menuepunkt schliessen.
      nav.addEventListener("click", function (event) {
        if (event.target.closest("a")) {
          nav.classList.remove("is-open");
          toggle.setAttribute("aria-expanded", "false");
        }
      });

      document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && nav.classList.contains("is-open")) {
          nav.classList.remove("is-open");
          toggle.setAttribute("aria-expanded", "false");
          toggle.focus();
        }
      });
    }

    if (header) {
      var onScroll = function () {
        header.classList.toggle("is-stuck", window.scrollY > 8);
      };
      onScroll();
      window.addEventListener("scroll", onScroll, { passive: true });
    }
  }

  /* ----------------------------------------------------------------------
     3. Lesefortschritt
     Anteil des bereits gescrollten Bereichs, auf 0..100 % normiert.
     -------------------------------------------------------------------- */
  function initProgress() {
    var bar = document.querySelector("[data-progress]");
    if (!bar) return;

    var update = function () {
      var doc = document.documentElement;
      var scrollable = doc.scrollHeight - doc.clientHeight;
      var ratio = scrollable > 0 ? doc.scrollTop / scrollable : 0;
      bar.style.width = Math.min(100, Math.max(0, ratio * 100)).toFixed(2) + "%";
    };

    update();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update, { passive: true });
  }

  /* ----------------------------------------------------------------------
     4. Einblenden beim Scrollen
     -------------------------------------------------------------------- */
  function initReveal() {
    var items = Array.prototype.slice.call(document.querySelectorAll("[data-reveal]"));
    if (!items.length) return;

    function showAll() {
      items.forEach(function (el) { el.classList.add("is-visible"); });
      items = [];
    }

    if (reduceMotion) { showAll(); return; }

    /* Bewusst ueber die Scrollposition statt ueber einen
       IntersectionObserver: wer schnell scrollt oder per Anker springt,
       kann an einem Observer vorbeirauschen, und das Element bliebe dann
       dauerhaft unsichtbar. Ein Durchlauf ueber neun Elemente kostet
       nichts, und er wird per requestAnimationFrame entprellt. */
    var ticking = false;

    function check() {
      ticking = false;
      var limit = window.innerHeight * 0.92;
      var rest = [];
      items.forEach(function (el) {
        var top = el.getBoundingClientRect().top;
        if (top < limit) {
          var delay = parseInt(el.getAttribute("data-reveal-delay") || "0", 10);
          setTimeout(function () { el.classList.add("is-visible"); }, delay);
        } else {
          rest.push(el);
        }
      });
      items = rest;
      if (!items.length) {
        window.removeEventListener("scroll", request);
        window.removeEventListener("resize", request);
      }
    }

    function request() {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(check);
    }

    check();
    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request, { passive: true });

    /* Sicherheitsnetz: was nach fuenf Sekunden immer noch wartet, wird
       gezeigt - ein unsichtbarer Beitrag waere schlimmer als eine
       ausgefallene Animation. */
    window.setTimeout(showAll, 5000);
  }

  /* ----------------------------------------------------------------------
     5a. Kategoriefilter der Startseite
     Rein clientseitig: die Karten tragen ihre Kategorien als data-Attribut.
     -------------------------------------------------------------------- */
  function initFilter() {
    var bar = document.querySelector("[data-filter-bar]");
    var list = document.querySelector("[data-post-list]");
    if (!bar || !list) return;

    var cards = list.querySelectorAll("[data-categories]");
    var empty = list.querySelector("[data-empty-note]");

    bar.addEventListener("click", function (event) {
      var button = event.target.closest("[data-filter]");
      if (!button) return;

      var wanted = button.getAttribute("data-filter");
      var shown = 0;

      bar.querySelectorAll("[data-filter]").forEach(function (b) {
        b.setAttribute("aria-pressed", b === button ? "true" : "false");
      });

      cards.forEach(function (card) {
        var cats = (card.getAttribute("data-categories") || "").split("|");
        var match = wanted === "*" || cats.indexOf(wanted) !== -1;
        card.classList.toggle("is-hidden", !match);
        if (match) shown++;
      });

      if (empty) empty.hidden = shown > 0;
    });
  }

  /* ----------------------------------------------------------------------
     5b. Inhaltsverzeichnis
     Wird aus den Ueberschriften des Artikels erzeugt — so bleibt es auch
     dann richtig, wenn der Text spaeter geaendert wird.
     -------------------------------------------------------------------- */
  function initToc() {
    var toc = document.querySelector("[data-toc]");
    var article = document.querySelector("[data-toc-source]");
    if (!toc || !article) return;

    var headings = article.querySelectorAll("h2, h3");
    if (headings.length < 3) return;   // Darunter lohnt sich kein Verzeichnis.

    var list = document.createElement("ol");
    var links = [];

    headings.forEach(function (heading, index) {
      if (!heading.id) {
        heading.id = "abschnitt-" + (index + 1);
      }
      var li = document.createElement("li");
      if (heading.tagName === "H3") li.className = "toc-h3";

      var a = document.createElement("a");
      a.href = "#" + heading.id;
      a.textContent = heading.textContent;
      li.appendChild(a);
      list.appendChild(li);
      links.push({ link: a, heading: heading });
    });

    toc.appendChild(list);
    toc.classList.add("has-items");

    /* Den gerade gelesenen Abschnitt markieren: aktiv ist die letzte
       Ueberschrift, die oberhalb eines Viertels der Fensterhoehe steht.
       Das ist stabiler als ein IntersectionObserver, der bei mehreren
       gleichzeitig sichtbaren Ueberschriften von der Reihenfolge der
       Meldungen abhaengt. */
    var ticking = false;

    function mark() {
      ticking = false;
      var line = window.innerHeight * 0.28;
      var active = 0;
      for (var i = 0; i < links.length; i++) {
        if (links[i].heading.getBoundingClientRect().top <= line) active = i;
      }
      for (var j = 0; j < links.length; j++) {
        links[j].link.classList.toggle("is-current", j === active);
      }
    }

    function request() {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(mark);
    }

    mark();
    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request, { passive: true });
  }

  function init() {
    initTheme();
    initNav();
    initProgress();
    initReveal();
    initFilter();
    initToc();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
