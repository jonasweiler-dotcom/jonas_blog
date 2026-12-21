# Anleitung: Geschützte Beiträge und Schach-Buchung

Zwei Funktionen, zwei Abschnitte. Beide sind so gebaut, dass sie auf GitHub
Pages ohne Server funktionieren.

---

## 1. Passwortgeschützte Beiträge

### Warum das so gebaut ist

GitHub Pages liefert nur statische Dateien aus — es gibt keinen Server, der
ein Passwort prüfen könnte. Dazu kommt: Dein Repository **muss öffentlich
sein**, weil GitHub Pages auf dem Free-Plan keine privaten Repositories
veröffentlicht. Jeder kann also die Markdown-Dateien im Repo lesen.

Ein Passwort-Gate, das nur im Browser prüft (`if (passwort === "...")`), wäre
deshalb wirkungslos: der Inhalt stünde trotzdem im Quelltext und im Repo.

Die Lösung hier geht einen anderen Weg: **Der Inhalt wird auf deinem Rechner
verschlüsselt, bevor du committest.** Ins Repository wandert nur Ciphertext.
Wer das Passwort nicht kennt, hat weder auf der Website noch im Repository
etwas in der Hand.

| Verfahren | Parameter |
|---|---|
| Schlüsselableitung | PBKDF2-HMAC-SHA256, 600.000 Iterationen, 16-Byte-Salt |
| Verschlüsselung | AES-256-GCM, 12-Byte-Nonce |
| Integrität | durch GCM selbst (AEAD) |

Salt und Nonce werden bei jedem Lauf neu gezogen. Derselbe Text ist daher nie
zweimal gleich verschlüsselt — aus der Git-Historie lässt sich nicht ablesen,
ob sich ein Inhalt geändert hat.

### Einen geschützten Beitrag schreiben — im Browser

Das ist der einfachste Weg: **keine Installation, kein Python, kein pip.**

Öffne das Werkzeug:

```
https://jonasweiler-dotcom.github.io/jonas_blog/werkzeug/verschluesseln.html
```

Oder, wenn du das Repository lokal hast, die Datei `werkzeug/verschluesseln.html`
per Doppelklick. Beides funktioniert — auch ohne Internetverbindung.

Dann:

1. Titel, Datum und Teaser eintragen, Text in Markdown schreiben
   (oder über „Aus Datei laden …" eine fertige `.md` einlesen).
2. Passwort zweimal eingeben, auf **Verschlüsseln** klicken.
3. Die beiden erzeugten Dateien herunterladen.
4. Sie ins Repository legen:
   - `<name>.json` → nach `assets/protected/`
   - `<name>.md` → nach `_posts/` (mit Datum) oder ins Hauptverzeichnis (ohne)

Hochladen geht ohne jedes Werkzeug direkt auf github.com über
**Add file → Upload files**.

Die Seite lädt nichts nach und sendet nichts: Text und Passwort verlassen
deinen Rechner nicht.

**Zum Datum:** Ein Datum in der Zukunft blendet den Beitrag bis dahin aus —
praktisch zum Vorschreiben, aber eine Stolperfalle, wenn er sofort sichtbar
sein soll.

### Bestehende Beiträge nachträglich schützen

Mehrere Dateien auf einmal gehen auch: Im Werkzeug auf **Aus Datei laden …**
klicken und alle gewünschten `.md`-Dateien aus `_posts/` zusammen auswählen.
Sie landen dann in einem Stapel und werden mit **einem** Passwort
verschlüsselt. Titel, Datum und Slug übernimmt das Werkzeug aus Dateiname und
Front Matter, die Adressen der Beiträge bleiben also unverändert.

Danach legst du die erzeugten `.md`-Dateien über die alten in `_posts/` —
sie heißen genauso. Die alten Klartext-Dateien verschwinden damit.

**Was dabei öffentlich bleibt:** Der Titel. Steht im Titel schon etwas
Privates („Was ein altes Buch über meinen Großvater erzählt hat"), dann
ändere ihn im Werkzeug auf etwas Neutraleres, bevor du verschlüsselst.

**Und was sich nicht mehr ändern lässt:** Beiträge, die bereits öffentlich
waren, stehen weiterhin im Klartext in der Git-Historie dieses Repositorys —
unter den alten Commit-URLs abrufbar. Wer sie entfernen will, muss die
Historie neu schreiben und force-pushen. Unabhängig davon können
Suchmaschinen und das Internet Archive den Text längst gespeichert haben;
das lässt sich nicht zurückholen.

### Alternativer Weg: das Python-Skript

Nur falls du Python ohnehin nutzt. Es erzeugt die gleichen Dateien.

```bash
pip install -r scripts/requirements.txt
```

Entwurf in `_protected_src/` ablegen (dieser Ordner ist in `.gitignore`
eingetragen und wird nie committet):

```markdown
---
title: "Titel des Beitrags"
date: 2026-12-24
teaser: "Was in der Übersicht steht, solange der Beitrag zu ist."
---

Hier steht der eigentliche Text.
```

Dann verschlüsseln:

```bash
python3 scripts/protect.py
```

Und committen:

```bash
git add assets/protected _posts *.md
```

```bash
git commit -m "Neuer geschützter Beitrag"
```

```bash
git push
```

### Was öffentlich bleibt

Sichtbar bleiben **Titel, Datum und der Teaser** — damit der Beitrag
verlinkbar ist und in der Übersicht auftaucht. Soll auch der Titel geheim
bleiben, nimm einen neutralen („Notizen", „Privat").

Nicht sichtbar und nicht auffindbar ist alles andere: Der Beitrag bekommt
automatisch `noindex, nofollow` und wird aus `sitemap.xml` ausgeschlossen.

### Zum Passwort

Der Ciphertext liegt öffentlich im Repository. Ein Angreifer kann Passwörter
also **offline** durchprobieren, ohne dass du etwas davon merkst — es gibt
keine Sperre nach zehn Fehlversuchen, die es bei einem Server gäbe.

Die 600.000 PBKDF2-Iterationen verteuern jeden Versuch erheblich, aber sie
ersetzen kein gutes Passwort. Nimm eine **Passphrase aus vier zufälligen
Wörtern** (`korb-anker-zimt-ruder`) statt acht kryptischer Zeichen: sie ist
leichter zu merken, leichter durchzugeben und deutlich schwerer zu raten.

Ein Passwort für alle Beiträge reicht; wenn du ein Beitrag einzeln schützen
willst, verschlüssle ihn mit `protect.py <datei>` und einem eigenen Passwort.

### Passwort ändern

Das Passwort steckt im Ciphertext. Zum Ändern verschlüsselst du die Beiträge
neu — und dafür brauchst du die **Klartext-Fassungen**. Bewahre sie auf, etwa
in `_protected_src/` (dieser Ordner wird nie committet) oder an einem anderen
sicheren Ort außerhalb des Repositorys. Ohne sie lässt sich das Passwort nicht
mehr wechseln.

Wer einen Beitrag bereits entschlüsselt hat, hat ihn natürlich gelesen — ein
neues Passwort macht das nicht rückgängig.

---

## 2. Schach-Buchungsseite

Die Seite liegt unter `/schach/` und ist bereits in der Navigation verlinkt.
Sie funktioniert **ab sofort**, auch ohne Kalender: Solange kein Cal.com-Link
eingetragen ist, zeigt sie eine E-Mail-Variante mit vorbereitetem Betreff.

### Cal.com einrichten

1. Konto anlegen auf [cal.com](https://cal.com) (kostenlos, Open Source).
2. Google Calendar verbinden — Cal.com gleicht dann deine Verfügbarkeit ab
   und bietet nur Zeiten an, in denen du tatsächlich frei bist.
3. Event-Typen anlegen. Aktuell sind zwei eingerichtet und mit der Seite
   verknüpft: `15min` (Blitzpartie) und `30min` (Schnellschach).
4. Den Link eintragen in `_config.yml`:

```yaml
chess:
  cal_link: "jonas/schach"     # ohne "https://cal.com/" davor
```

Steht dein Kalender unter `https://cal.com/jonas/schach`, trägst du
`jonas/schach` ein. Zeigst du lieber alle Event-Typen zur Auswahl, nimm nur
deinen Benutzernamen: `jonas`.

### Spielformen anpassen

Die Karten über dem Kalender stehen in `_config.yml` unter `chess.formats`:

```yaml
    - piece: "♙"
      title: "Blitzpartie"
      duration: "15 Minuten"
      event: "15min"
      description: "Fünf Minuten pro Seite, ohne Inkrement."
```

`event` ist der Slug des Event-Typs in Cal.com — steht er unter
`https://cal.com/jonasweiler/15min`, gehört hier `15min` hin. Ein Klick auf
die Karte lädt dann den Kalender direkt bei diesem Termin; dieser Klick ist
zugleich die Einwilligung in die Verbindung zu Cal.com.

Legst du in Cal.com einen weiteren Event-Typ an, etwa für eine klassische
Partie, ergänze hier einfach einen Block mit dem passenden `event`-Slug. Ohne
`event` bleibt die Karte reine Information und ist nicht klickbar.

Texte ändern, Karten löschen oder hinzufügen geht jederzeit — das Layout
passt sich an.

**Sprache und Zeitzone** richten sich nach dem Browser deiner Besucher: Ein
deutscher Browser bekommt den Kalender auf Deutsch und in `Europe/Berlin`
angezeigt, ohne dass du etwas einstellen musst.

### Zwei-Klick-Lösung

Der Kalender wird **nicht automatisch geladen**. Erst ein Klick auf „Kalender
laden" bindet ihn ein.

Das ist Absicht: Sobald das eingebettete `iframe` lädt, überträgt der Browser
die IP-Adresse deiner Besucher an Cal.com in die USA. Das ist eine
Übermittlung personenbezogener Daten an einen Dritten und braucht eine
Rechtsgrundlage. Mit dem vorgeschalteten Klick ist das eine Einwilligung nach
Art. 6 Abs. 1 lit. a DSGVO. Ohne ihn müsstest du dich auf ein berechtigtes
Interesse berufen — bei einem eingebetteten US-Dienst eine angreifbare
Position, gerade auf einer Seite mit deutschem Impressum.

Die Datenschutzerklärung ist bereits um die passenden Abschnitte ergänzt
(Punkt 5 und 6). Sie bleibt eine Vorlage und keine Rechtsberatung.

---

## 3. Lokal testen

```bash
bundle install
```

```bash
bundle exec jekyll serve
```

Dann `http://localhost:4000/jonas_blog/` aufrufen.

**Wichtig:** Ruf die Seite über `localhost` auf, nicht über die IP-Adresse
deines Rechners. Die Web-Crypto-API des Browsers arbeitet nur in einem
„secure context" — also unter `https` oder auf `localhost`. Über
`http://192.168.x.x` lässt sich kein geschützter Beitrag entschlüsseln.

Falls der Build mit `Invalid US-ASCII character` abbricht, fehlt deiner Shell
die UTF-8-Einstellung:

```bash
LANG=C.UTF-8 LC_ALL=C.UTF-8 bundle exec jekyll serve
```

---

## 4. Wenn der Schutz einmal mehr leisten soll

Das hier beschriebene Verfahren ist kryptographisch stabil, hat aber zwei
bauartbedingte Grenzen: Es gibt keine Benutzerverwaltung (ein Passwort für
alle), und ein einmal verteiltes Passwort lässt sich nicht gezielt wieder
entziehen.

Brauchst du irgendwann echte Zugriffskontrolle — einzelne Personen, Login per
E-Mail, Entzug von Zugängen —, führt der Weg über ein anderes Hosting.
**Cloudflare Pages mit Cloudflare Access** ist dafür die naheliegendste
Variante: serverseitige Authentifizierung, für bis zu 50 Nutzer kostenlos, mit
Einmal-PIN per E-Mail oder Google-Login. Dafür brauchst du eine eigene Domain
bei Cloudflare; das Repository kann dann auch privat werden.

---

## Die Seiten zu Bachelor- und Masterarbeit

Beide Seiten liegen als normale Markdown-Dateien im Hauptverzeichnis:

- `bachelorarbeit.md` → erreichbar unter `/bachelorarbeit/`
- `masterarbeit.md` → erreichbar unter `/masterarbeit/`

Sie sind **nicht** passwortgeschützt und stehen in der Navigation (Kopf und
Fuß), eingetragen in `_config.yml`.

### Die Eckdaten im Kopf ändern

Oben in jeder Datei steht ein Block zwischen zwei `---`-Zeilen. Die Felder
`abschluss`, `hochschule`, `betreuung`, `abgabe` und `fachgebiet` landen
automatisch im Kasten unter der Überschrift. Lässt du ein Feld weg, verschwindet
die Zeile einfach.

### Einen Fachkasten einbauen

Die aufklappbaren Abschnitte für Formeln sehen so aus:

{% raw %}
```html
<details class="detail">
<summary>Beschriftung des Knopfs</summary>
<div class="detail-body" markdown="1">

Hier normaler Text. Das `markdown="1"` ist wichtig, sonst bleibt
Markdown in diesem Kasten unübersetzt.

</div>
</details>
```
{% endraw %}

Eine zentrierte Formel setzt du mit `<div class="formula">…</div>`.

### Die Diagramme

Die acht Abbildungen liegen als SVG in `_includes/svg/` und werden mit
`{% raw %}{% include svg/name.svg %}{% endraw %}` eingebunden. Sie sind **nicht von Hand gezeichnet**,
sondern werden gerechnet — die Voronoi-Zellen, der Delaunay-Graph, der Irrweg
und die Kurven stammen aus `scripts/make_diagrams.py`.

Wenn du ein Diagramm ändern willst, änderst du also das Skript und lässt es
neu laufen:

```bash
pip install -r scripts/requirements.txt
python3 scripts/make_diagrams.py
```

Es überschreibt die Dateien in `_includes/svg/` direkt. Ohne Python geht hier
nichts — anders als beim Verschlüsseln gibt es dafür kein Browser-Werkzeug.
Solange du die Diagramme nicht anfassen willst, brauchst du das aber auch nicht:
Die fertigen SVG-Dateien liegen im Repo.

Die Farben stehen **nicht** in den SVG-Dateien, sondern in `assets/css/style.css`
(Abschnitt „Abschlussarbeiten"). Die Formen tragen nur Klassennamen wie
`d-point` oder `d-curve`. Wenn du also das Farbschema des Blogs änderst, ändern
sich die Diagramme automatisch mit.
