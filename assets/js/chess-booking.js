/* ---------------------------------------------------------------------------
 * chess-booking.js - Laedt den Cal.com-Kalender erst nach Zustimmung.
 *
 * Die Seite liefert den Kalender zunaechst nur als URL in einem
 * data-Attribut aus. Erst ein Klick auf "Kalender laden" erzeugt das iframe.
 * Vorher geht keine einzige Anfrage an Cal.com - entsprechend erfaehrt
 * Cal.com auch nichts von Besuchern, die nur die Seite lesen.
 *
 * Die Zustimmung wird im sessionStorage gemerkt, damit der Kalender beim
 * Neuladen nicht erneut bestaetigt werden muss. Bewusst sessionStorage und
 * nicht localStorage: eine Einwilligung soll nicht unbegrenzt fortwirken.
 * ------------------------------------------------------------------------ */

(function () {
  "use strict";

  var STORAGE_KEY = "chess.calendarConsent";

  /**
   * Baut das iframe und ersetzt damit den Zustimmungs-Dialog.
   *
   * Die sandbox-Attribute erlauben Cal.com genau das, was fuer die Buchung
   * noetig ist (eigene Skripte, Formulare, Pop-ups fuer die Bestaetigung),
   * aber nicht mehr - insbesondere kein Zugriff auf diese Seite.
   */
  function loadCalendar(container, eventSlug) {
    var source = container.getAttribute("data-cal-src");

    /* Wurde eine Spielform angeklickt, haengen wir deren Event-Slug an den
       Basispfad: aus "cal.com/jonasweiler?theme=light" wird
       "cal.com/jonasweiler/15min?theme=light". */
    if (eventSlug) {
      var parts = source.split("?");
      source = parts[0].replace(/\/+$/, "") + "/" + eventSlug +
               (parts[1] ? "?" + parts[1] : "");
    }
    /* Cal.com bekommt das Farbschema der Seite mit, damit der Kalender
       nicht als weisser Block im dunklen Layout steht. Ein bereits in der
       URL gesetztes theme wird dabei ersetzt. */
    var scheme = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
    source = source.replace(/([?&])theme=[^&]*/, "$1theme=" + scheme);
    if (source.indexOf("theme=") === -1) {
      source += (source.indexOf("?") === -1 ? "?" : "&") + "theme=" + scheme;
    }

    var title = container.getAttribute("data-cal-title") || "Terminbuchung";
    var consent = container.querySelector("[data-chess-consent]");

    var frame = document.createElement("iframe");
    frame.src = source;
    frame.title = title;
    frame.className = "chess-iframe";
    /* KEIN loading="lazy": ein Element, das waehrend des Ladens ausgeblendet
       ist, wird vom Lazy-Loading nie geladen - das load-Ereignis bliebe aus
       und der Kalender damit fuer immer unsichtbar. Hier wird ohnehin erst
       nach dem Klick geladen, ein Aufschub waere also sinnlos. */
    frame.setAttribute(
      "sandbox",
      "allow-scripts allow-same-origin allow-forms allow-popups allow-popups-to-escape-sandbox"
    );
    /* Kein Referrer: Cal.com muss nicht erfahren, von welcher Unterseite
       aus gebucht wurde. */
    frame.referrerPolicy = "no-referrer";

    /* Platzhalter anzeigen, bis das iframe geladen ist. */
    container.classList.add("is-loading");

    function markLoaded() {
      container.classList.remove("is-loading");
      container.classList.add("is-loaded");
    }
    frame.addEventListener("load", markLoaded);

    /* Sicherheitsnetz: Bleibt das load-Ereignis aus - etwa weil Cal.com
       langsam antwortet oder der Browser es bei einem sandboxed iframe
       unterdrueckt -, zeigen wir den Kalender nach acht Sekunden trotzdem.
       Lieber ein noch ladender Kalender als ein dauerhaft leerer Kasten. */
    window.setTimeout(markLoaded, 8000);

    if (consent) {
      consent.remove();
    }
    container.appendChild(frame);

    try {
      window.sessionStorage.setItem(STORAGE_KEY, "1");
    } catch (error) {
      /* Privater Modus: dann eben bei jedem Seitenaufruf neu fragen. */
    }
  }

  function init() {
    var container = document.querySelector("[data-chess-embed]");
    if (!container) {
      return;
    }

    var button = container.querySelector("[data-chess-consent-button]");
    if (button) {
      button.addEventListener("click", function () {
        loadCalendar(container);
      });
    }

    /* Die Spielform-Karten: laden den Kalender direkt beim passenden Termin
       und holen den Buchungsbereich ins Bild. */
    var cards = document.querySelectorAll("[data-chess-format]");
    Array.prototype.forEach.call(cards, function (card) {
      card.addEventListener("click", function () {
        if (!container.querySelector("iframe")) {
          loadCalendar(container, card.getAttribute("data-cal-event"));
        }
        container.scrollIntoView({ behavior: "smooth", block: "center" });
      });
    });

    /* Wurde in dieser Sitzung schon zugestimmt, direkt laden. */
    var alreadyConsented = false;
    try {
      alreadyConsented = window.sessionStorage.getItem(STORAGE_KEY) === "1";
    } catch (error) {
      alreadyConsented = false;
    }
    if (alreadyConsented) {
      loadCalendar(container);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
