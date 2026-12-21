/* ---------------------------------------------------------------------------
 * protected.js - Entschluesselt passwortgeschuetzte Seiten im Browser.
 *
 * Gegenstueck zu scripts/protect.py. Der Ablauf:
 *
 *   1. Payload (JSON mit Salt, Nonce, Ciphertext) per fetch laden
 *   2. Aus dem eingegebenen Passwort via PBKDF2-HMAC-SHA256 einen
 *      256-Bit-Schluessel ableiten
 *   3. Ciphertext mit AES-256-GCM entschluesseln
 *   4. Das enthaltene HTML in die Seite einsetzen
 *
 * Es gibt hier bewusst KEINEN Passwort-Vergleich. Ob das Passwort stimmt,
 * zeigt sich allein daran, ob AES-GCM die Authentifizierung besteht: bei
 * einem falschen Schluessel wirft decrypt() eine Exception. Dadurch liegt im
 * ausgelieferten Code nichts, womit sich ein Passwort pruefen liesse, ohne
 * den ganzen Entschluesselungsversuch zu unternehmen.
 *
 * Die Web Crypto API (window.crypto.subtle) steht nur in einem "secure
 * context" zur Verfuegung, also unter https oder auf localhost. GitHub Pages
 * liefert ausschliesslich ueber https aus, lokal muss `jekyll serve` auf
 * localhost laufen (nicht ueber die LAN-IP aufgerufen werden).
 * ------------------------------------------------------------------------ */

(function () {
  "use strict";

  /** Schluessel im sessionStorage - gilt nur fuer den aktuellen Tab-Besuch. */
  var STORAGE_KEY = "blog.unlock";

  /* ---------------------------------------------------------------------
   * Hilfsfunktionen
   * ------------------------------------------------------------------ */

  /** Base64-String -> Uint8Array (WebCrypto arbeitet nur mit Bytes). */
  function fromBase64(value) {
    var binary = window.atob(value);
    var bytes = new Uint8Array(binary.length);
    for (var i = 0; i < binary.length; i++) {
      bytes[i] = binary.charCodeAt(i);
    }
    return bytes;
  }

  /**
   * Leitet den AES-Schluessel aus dem Passwort ab.
   *
   * Die Parameter (Iterationszahl, Salt) kommen aus dem Payload und sind
   * nicht hartkodiert. So bleiben aeltere Seiten lesbar, wenn die Vorgaben
   * in protect.py spaeter einmal angehoben werden.
   */
  async function deriveKey(password, payload) {
    var baseKey = await crypto.subtle.importKey(
      "raw",
      new TextEncoder().encode(password),
      { name: "PBKDF2" },
      false,
      ["deriveKey"]
    );

    return crypto.subtle.deriveKey(
      {
        name: "PBKDF2",
        salt: fromBase64(payload.salt),
        iterations: payload.iterations,
        hash: "SHA-256"
      },
      baseKey,
      { name: "AES-GCM", length: 256 },
      false,                // nicht exportierbar - der Schluessel verlaesst die Crypto-Engine nie
      ["decrypt"]
    );
  }

  /**
   * Entschluesselt den Payload.
   * Wirft bei falschem Passwort (GCM-Authentifizierungsfehler).
   */
  async function decryptPayload(password, payload) {
    var key = await deriveKey(password, payload);
    var plaintext = await crypto.subtle.decrypt(
      { name: "AES-GCM", iv: fromBase64(payload.nonce) },
      key,
      fromBase64(payload.ciphertext)
    );
    return new TextDecoder().decode(plaintext);
  }

  /* ---------------------------------------------------------------------
   * Oberflaeche
   * ------------------------------------------------------------------ */

  function init() {
    var gate = document.querySelector("[data-protected-gate]");
    if (!gate) {
      return;
    }

    var form = gate.querySelector("[data-protected-form]");
    var input = gate.querySelector("[data-protected-input]");
    var button = gate.querySelector("[data-protected-submit]");
    var status = gate.querySelector("[data-protected-status]");
    var target = document.querySelector("[data-protected-content]");
    var payloadUrl = gate.getAttribute("data-payload");

    /* Ohne Web Crypto (sehr alte Browser oder Aufruf ueber http) kann hier
       nichts entschluesselt werden - das sagen wir ehrlich, statt ein
       Formular anzubieten, das ohnehin scheitern wuerde. */
    if (!window.crypto || !window.crypto.subtle) {
      status.className = "protected-status is-error";
      status.textContent =
        "Dieser Browser stellt keine Verschl\u00fcsselungs-Funktionen bereit. " +
        "Bitte rufe die Seite \u00fcber https auf und nutze einen aktuellen Browser.";
      form.hidden = true;
      return;
    }

    function setStatus(message, kind) {
      status.textContent = message;
      status.className = "protected-status" + (kind ? " is-" + kind : "");
    }

    /** Payload nur einmal laden und danach wiederverwenden. */
    var payloadPromise = null;
    function loadPayload() {
      if (!payloadPromise) {
        payloadPromise = fetch(payloadUrl, { cache: "no-store" }).then(function (response) {
          if (!response.ok) {
            throw new Error("HTTP " + response.status);
          }
          return response.json();
        });
      }
      return payloadPromise;
    }

    /** Setzt den entschluesselten Inhalt ein und blendet das Gate aus. */
    function reveal(html) {
      target.innerHTML = html;
      target.hidden = false;
      gate.hidden = true;

      /* Falls der Inhalt einen Anker enthaelt, auf den verlinkt wurde,
         springen wir jetzt nachtraeglich dorthin. */
      if (window.location.hash) {
        var anchor = target.querySelector(window.location.hash);
        if (anchor) {
          anchor.scrollIntoView();
        }
      }
    }

    async function unlock(password, options) {
      var silent = options && options.silent;

      if (!silent) {
        button.disabled = true;
        /* Die Ableitung mit 600.000 Iterationen laeuft im Hauptthread und
           dauert je nach Geraet ein bis zwei Sekunden. Ohne Rueckmeldung
           wirkt die Seite in dieser Zeit eingefroren. */
        setStatus("Entschl\u00fcsselung l\u00e4uft \u2026", "busy");
      }

      try {
        var payload = await loadPayload();
        var html = await decryptPayload(password, payload);

        /* Nur ein erfolgreich entschluesselter Inhalt wird gemerkt, damit
           andere geschuetzte Seiten derselben Sitzung nicht erneut nach dem
           Passwort fragen. sessionStorage statt localStorage: beim Schliessen
           des Tabs ist das Passwort wieder weg. */
        try {
          window.sessionStorage.setItem(STORAGE_KEY, password);
        } catch (storageError) {
          /* Privater Modus o. Ae. - nicht schlimm, dann eben pro Seite. */
        }

        reveal(html);
      } catch (error) {
        if (silent) {
          /* Gemerktes Passwort passt zu dieser Seite nicht: stillschweigend
             verwerfen und das Formular anzeigen. */
          window.sessionStorage.removeItem(STORAGE_KEY);
          return;
        }

        button.disabled = false;

        if (error instanceof TypeError || /HTTP \d+/.test(error.message)) {
          setStatus(
            "Der verschl\u00fcsselte Inhalt konnte nicht geladen werden. " +
            "Bitte pr\u00fcfe deine Verbindung und lade die Seite neu.",
            "error"
          );
        } else {
          setStatus("Das Passwort ist nicht korrekt.", "error");
          input.value = "";
          input.focus();
        }
      }
    }

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var password = input.value;
      if (password) {
        unlock(password, { silent: false });
      }
    });

    /* Passwort aus der laufenden Sitzung automatisch probieren. */
    var remembered = null;
    try {
      remembered = window.sessionStorage.getItem(STORAGE_KEY);
    } catch (storageError) {
      remembered = null;
    }
    if (remembered) {
      unlock(remembered, { silent: true });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
