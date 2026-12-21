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

### Einmalige Einrichtung

```bash
pip install -r scripts/requirements.txt
```

### Einen geschützten Beitrag schreiben

**Schritt 1:** Entwurf in `_protected_src/` anlegen. Dieser Ordner ist in
`.gitignore` eingetragen und wird **niemals** committet.

Für einen Blogbeitrag (Dateiname beginnt mit dem Datum):

```
_protected_src/2026-12-24-mein-privater-beitrag.md
```

Für eine normale Unterseite (ohne Datum im Namen):

```
_protected_src/notizen.md
```

Inhalt der Datei:

```markdown
---
title: "Titel des Beitrags"
date: 2026-12-24
teaser: "Was in der Übersicht steht, solange der Beitrag zu ist."
protected_hint: "Optionaler eigener Text im Passwort-Dialog."
---

Hier steht der eigentliche Text. Ganz normales Markdown.
```

**Schritt 2:** Verschlüsseln.

```bash
python3 scripts/protect.py
```

Das Skript fragt nach dem Passwort und erzeugt zwei Dateien:

- `assets/protected/<name>.json` — der verschlüsselte Inhalt
- `_posts/<name>.md` bzw. `<name>.md` — die öffentliche Hülle

Nur eine einzelne Datei verschlüsseln:

```bash
python3 scripts/protect.py 2026-12-24-mein-privater-beitrag.md
```

**Schritt 3:** Committen und pushen.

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
neu — die Klartext-Fassungen in `_protected_src/` brauchst du dafür noch.
**Lösche diesen Ordner also nicht.** Leg am besten ein Backup an einem Ort an,
der nicht im Repository liegt (Passwortmanager, verschlüsseltes Laufwerk).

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
3. Event-Typen anlegen, passend zu den drei Karten auf der Seite:
   Blitzpartie (30 min), Schnellschach (60 min), Klassische Partie (120 min).
4. Den Link eintragen in `_config.yml`:

```yaml
chess:
  cal_link: "jonas/schach"     # ohne "https://cal.com/" davor
```

Steht dein Kalender unter `https://cal.com/jonas/schach`, trägst du
`jonas/schach` ein. Zeigst du lieber alle Event-Typen zur Auswahl, nimm nur
deinen Benutzernamen: `jonas`.

### Spielformen anpassen

Die drei Karten über dem Kalender stehen ebenfalls in `_config.yml` unter
`chess.formats`. Du kannst Texte ändern, Karten löschen oder weitere
hinzufügen — das Layout passt sich an.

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
