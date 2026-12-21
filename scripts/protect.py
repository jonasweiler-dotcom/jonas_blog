#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# protect.py - Verschluesselt einzelne Seiten des Blogs fuer GitHub Pages.
#
# HINTERGRUND
# -----------
# GitHub Pages liefert ausschliesslich statische Dateien aus: es gibt keinen
# Server, der ein Passwort pruefen koennte (kein Basic Auth, kein .htaccess).
# Zusaetzlich muss dieses Repository oeffentlich sein, weil GitHub Pages auf
# dem Free-Plan keine privaten Repositories veroeffentlicht. Ein Passwort-Gate,
# das nur im Browser "if (pw == ...)" prueft, waere daher wirkungslos.
#
# Dieses Skript loest das Problem anders: der Seiteninhalt wird lokal mit
# AES-256-GCM verschluesselt. Ins Repository wandert nur der Ciphertext. Wer
# das Passwort nicht kennt, hat weder auf der Website noch im Repository eine
# Chance - unabhaengig davon, wie gut er sich mit JavaScript auskennt.
#
# KRYPTOGRAPHIE
# -------------
#   Schluesselableitung : PBKDF2-HMAC-SHA256, 600.000 Iterationen, 16-Byte-Salt
#                         (OWASP-Empfehlung fuer PBKDF2-SHA256, Stand 2023)
#   Verschluesselung    : AES-256-GCM mit 12-Byte-Nonce (NIST SP 800-38D)
#   Integritaet         : durch GCM selbst (AEAD). Ein falsches Passwort fuehrt
#                         zu einem Authentifizierungsfehler - es braucht also
#                         keinen separaten Passwort-Hash, der Angreifern ein
#                         zusaetzliches Angriffsziel bieten wuerde.
#
# Salt und Nonce werden pro Datei und pro Lauf neu gezogen. Dadurch ist
# derselbe Klartext nie zweimal identisch verschluesselt, und ein Angreifer
# kann aus der Git-Historie nicht ablesen, ob sich ein Inhalt geaendert hat.
#
# ABLAUF
# ------
#   1. Klartext-Entwurf in  _protected_src/  ablegen (wird nie committet)
#   2. python3 scripts/protect.py
#   3. Passwort eingeben
#   4. Skript erzeugt:
#        assets/protected/<slug>.json  - der verschluesselte Payload
#        <slug>.md bzw. _posts/<name>.md - die oeffentliche Huelle
#   5. git add / commit / push
#
# ABHAENGIGKEITEN:  pip install -r scripts/requirements.txt
# ---------------------------------------------------------------------------

from __future__ import annotations

import argparse
import base64
import getpass
import hashlib
import json
import os
import re
import secrets
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    import markdown
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ImportError as exc:  # pragma: no cover - reine Bedienhilfe
    sys.exit(
        f"Fehlende Abhaengigkeit: {exc.name}\n"
        "Bitte einmalig installieren:\n"
        "    pip install -r scripts/requirements.txt"
    )


# --- Krypto-Parameter ------------------------------------------------------
# Diese Werte landen mit im Payload, damit das Browser-Skript sie nicht
# hartkodieren muss und spaetere Aenderungen alte Seiten nicht unlesbar machen.
PBKDF2_ITERATIONS = 600_000
SALT_BYTES = 16          # 128 Bit, deutlich ueber dem NIST-Minimum von 32 Bit
NONCE_BYTES = 12         # 96 Bit - der fuer GCM empfohlene Standardwert
KEY_BYTES = 32           # 256 Bit -> AES-256
PAYLOAD_VERSION = 1

# --- Projektpfade ----------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = REPO_ROOT / "_protected_src"
PAYLOAD_DIR = REPO_ROOT / "assets" / "protected"
POSTS_DIR = REPO_ROOT / "_posts"

# Dateinamen wie "2026-12-21-titel.md" werden als Blogbeitrag behandelt und
# landen in _posts/; alles andere wird eine normale Unterseite im Wurzelordner.
POST_FILENAME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-")

# Front-Matter-Schluessel, die das Skript selbst setzt und daher nicht aus der
# Quelldatei uebernommen werden duerfen.
RESERVED_KEYS = {"layout", "protected", "protected_payload", "sitemap"}

# Schluessel, die Inhalt verraten wuerden. Sie werden beim Verschluesseln
# verworfen, denn sie landen sonst im Klartext in der oeffentlichen Huelle -
# und damit in der Beitragsuebersicht, im RSS-Feed und in den Meta-Angaben.
# "excerpt" ist per Definition ein woertlicher Auszug aus dem Beitrag und
# damit genau das, was nicht nach draussen soll.
CONTENT_LEAKING_KEYS = {"excerpt", "description", "summary"}


@dataclass
class SourcePage:
    """Eine eingelesene Klartext-Quelle aus _protected_src/."""

    path: Path
    front_matter: dict[str, str]
    body: str

    @property
    def slug(self) -> str:
        """Dateiname ohne Datum und Endung, z. B. 'turnier-notizen'."""
        stem = self.path.stem
        return POST_FILENAME_RE.sub("", stem)

    @property
    def is_post(self) -> bool:
        return bool(POST_FILENAME_RE.match(self.path.stem))


# ---------------------------------------------------------------------------
# Einlesen
# ---------------------------------------------------------------------------

def parse_front_matter(text: str, path: Path) -> tuple[dict[str, str], str]:
    """Trennt YAML-Front-Matter vom Inhalt.

    Bewusst ein sehr einfacher Parser: unterstuetzt flache
    "schluessel: wert"-Paare, was fuer Titel, Datum und Beschreibung genuegt.
    So bleibt PyYAML als Abhaengigkeit aussen vor.
    """
    if not text.startswith("---"):
        return {}, text

    # Der Block endet an der naechsten Zeile, die nur aus '---' besteht.
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        return {}, text

    front_matter: dict[str, str] = {}
    for line_number, line in enumerate(parts[1].splitlines(), start=2):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            print(f"  ! {path.name}:{line_number} uebersprungen: '{line}'")
            continue
        key, value = line.split(":", 1)
        front_matter[key.strip()] = value.strip().strip("\"'")

    return front_matter, parts[2].lstrip("\n")


def read_sources() -> list[SourcePage]:
    """Liest alle Markdown-Dateien aus _protected_src/ ein."""
    if not SOURCE_DIR.is_dir():
        sys.exit(
            f"Ordner {SOURCE_DIR.relative_to(REPO_ROOT)}/ existiert nicht.\n"
            "Lege ihn an und schreibe deine geschuetzten Seiten hinein."
        )

    pages: list[SourcePage] = []
    for path in sorted(SOURCE_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        front_matter, body = parse_front_matter(text, path)
        if not body.strip():
            print(f"  ! {path.name} hat keinen Inhalt - uebersprungen.")
            continue
        pages.append(SourcePage(path=path, front_matter=front_matter, body=body))
    return pages


# ---------------------------------------------------------------------------
# Verschluesseln
# ---------------------------------------------------------------------------

# Liquid-Ausdruecke, die Jekyll sonst beim Bauen aufloesen wuerde.
LIQUID_URL_RE = re.compile(
    r"\{\{\s*['\"]([^'\"]+)['\"]\s*\|\s*(?:relative_url|absolute_url)\s*\}\}"
)
LIQUID_BASEURL_RE = re.compile(r"\{\{\s*site\.baseurl\s*\}\}")


def resolve_liquid(body: str, baseurl: str) -> str:
    """Loest Liquid-Ausdruecke auf, bevor verschluesselt wird.

    Jekyll bekommt den Inhalt eines geschuetzten Beitrags nie zu Gesicht - er
    liegt verschluesselt vor und wird erst im Browser eingesetzt. Ein
    Ausdruck wie {{ '/Assets/bild.png' | relative_url }} bliebe daher woertlich
    im src-Attribut stehen, und das Bild wuerde nicht geladen. Also ersetzen
    wir solche Ausdruecke hier durch den fertigen Pfad.
    """
    body = LIQUID_URL_RE.sub(lambda m: baseurl + "/" + m.group(1).lstrip("/"), body)
    return LIQUID_BASEURL_RE.sub(baseurl, body)


def render_markdown(body: str) -> str:
    """Rendert Markdown zu HTML.

    Das geschieht hier und nicht im Browser, damit im Auslieferungszustand
    kein Markdown-Renderer nachgeladen werden muss und der entschluesselte
    Inhalt direkt eingesetzt werden kann. Die aktivierten Erweiterungen bilden
    Kramdown (Jekylls Renderer) so weit nach, wie es fuer Fliesstext noetig
    ist: Tabellen, Fussnoten, Code-Bloecke und typografische Anfuehrungszeichen.
    """
    return markdown.markdown(
        body,
        extensions=["extra", "sane_lists", "smarty", "toc"],
        output_format="html5",
    )


def encrypt(plaintext_html: str, password: str) -> dict:
    """Verschluesselt das gerenderte HTML und liefert den Payload als dict."""
    salt = secrets.token_bytes(SALT_BYTES)
    nonce = secrets.token_bytes(NONCE_BYTES)

    # PBKDF2 streckt das (meist kurze, menschliche) Passwort zu einem
    # 256-Bit-Schluessel. Die hohe Iterationszahl macht Woerterbuchangriffe
    # teuer - sie ist die eigentliche Schutzwirkung gegen schwache Passwoerter.
    key = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS, dklen=KEY_BYTES
    )

    ciphertext = AESGCM(key).encrypt(nonce, plaintext_html.encode("utf-8"), None)

    b64 = lambda raw: base64.b64encode(raw).decode("ascii")  # noqa: E731
    return {
        "v": PAYLOAD_VERSION,
        "kdf": "PBKDF2-HMAC-SHA256",
        "iterations": PBKDF2_ITERATIONS,
        "cipher": "AES-256-GCM",
        "salt": b64(salt),
        "nonce": b64(nonce),
        "ciphertext": b64(ciphertext),
    }


# ---------------------------------------------------------------------------
# Schreiben
# ---------------------------------------------------------------------------

# Werte, die YAML selbst deuten soll und die daher nicht in Anfuehrungszeichen
# gehoeren: Listen in eckigen Klammern, Zahlen, Wahrheitswerte und Datumsangaben.
YAML_LIST_RE = re.compile(r"^\[.*\]$", re.DOTALL)
YAML_NUMBER_RE = re.compile(r"^-?\d+(\.\d+)?$")
YAML_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}([ T][\d:.]+(\s*[+-]\d{4}|Z)?)?$")
YAML_BOOL_WORDS = {"true", "false", "null", "~", "yes", "no"}


def yaml_value(value: str) -> str:
    """Bereitet einen Front-Matter-Wert fuer die Ausgabe auf.

    Ein pauschales Einpacken in Anfuehrungszeichen waere falsch: aus der Liste
    "[Buecher]" wuerde dann die Zeichenkette "[Buecher]", und Jekyll zeigt in
    der Beitragsuebersicht zwei Kategorien namens "[psychologie," und
    "wissenschaft]" an. Strukturen, die YAML selbst deuten soll, werden daher
    unveraendert durchgereicht; alles andere wird zitiert, damit Sonderzeichen
    wie Doppelpunkte den Block nicht zerlegen.
    """
    value = str(value).strip()
    if (
        YAML_LIST_RE.match(value)
        or YAML_NUMBER_RE.match(value)
        or YAML_DATE_RE.match(value)
        or value.lower() in YAML_BOOL_WORDS
    ):
        return value
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def yaml_quote(value: str) -> str:
    """Setzt einen Wert immer in doppelte Anfuehrungszeichen (fuer Pfade)."""
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def build_wrapper(page: SourcePage, payload_url: str) -> str:
    """Erzeugt die oeffentliche Markdown-Huelle.

    Diese Datei enthaelt bewusst keinen Inhalt, sondern nur Metadaten und den
    Verweis auf den Payload. Titel und Datum bleiben sichtbar, damit die Seite
    verlinkbar und in der Beitragsliste auffindbar ist.
    """
    lines = [
        "---",
        "layout: protected",
        "protected: true",
        # jekyll-sitemap wertet diesen Schluessel aus: die Seite taucht dann
        # nicht in sitemap.xml auf. Das noindex im <head> allein genuegt nicht,
        # denn eine Sitemap laedt Suchmaschinen aktiv zum Besuch ein.
        "sitemap: false",
        f"protected_payload: {yaml_quote(payload_url)}",
    ]

    for key, value in page.front_matter.items():
        if key in RESERVED_KEYS or key in CONTENT_LEAKING_KEYS:
            continue
        lines.append(f"{key}: {yaml_value(value)}")

    lines += [
        "---",
        "",
        # Bewusst ohne den Namen der Quelldatei: dieser Kommentar landet im
        # RSS-Feed und damit in der Oeffentlichkeit.
        "<!-- Verschluesselter Beitrag. Erzeugt von scripts/protect.py. -->",
        "",
    ]
    return "\n".join(lines)


def target_path(page: SourcePage) -> Path:
    """Bestimmt, wohin die oeffentliche Huelle geschrieben wird."""
    if page.is_post:
        return POSTS_DIR / f"{page.path.stem}.md"
    return REPO_ROOT / f"{page.slug}.md"


def process(page: SourcePage, password: str, baseurl: str) -> None:
    """Verschluesselt eine Quelle und schreibt Payload plus Huelle."""
    html = render_markdown(resolve_liquid(page.body, baseurl))
    payload = encrypt(html, password)

    PAYLOAD_DIR.mkdir(parents=True, exist_ok=True)
    payload_file = PAYLOAD_DIR / f"{page.slug}.json"
    payload_file.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    wrapper = target_path(page)
    wrapper.parent.mkdir(parents=True, exist_ok=True)
    wrapper.write_text(
        build_wrapper(page, f"{baseurl}/assets/protected/{page.slug}.json"),
        encoding="utf-8",
    )

    verworfen = sorted(set(page.front_matter) & CONTENT_LEAKING_KEYS)
    if verworfen:
        print(f"      (verworfen, da inhaltsverraetend: {', '.join(verworfen)})")

    size_kb = payload_file.stat().st_size / 1024
    print(f"  + {page.path.name}")
    print(f"      -> {payload_file.relative_to(REPO_ROOT)} ({size_kb:.1f} kB)")
    print(f"      -> {wrapper.relative_to(REPO_ROOT)}")


# ---------------------------------------------------------------------------
# Einstiegspunkt
# ---------------------------------------------------------------------------

def read_baseurl() -> str:
    """Liest baseurl aus _config.yml, damit Pfade auch im Unterordner stimmen."""
    config = REPO_ROOT / "_config.yml"
    if config.is_file():
        for line in config.read_text(encoding="utf-8").splitlines():
            if line.startswith("baseurl:"):
                return line.split(":", 1)[1].strip().strip("\"'").rstrip("/")
    return ""


def ask_password() -> str:
    """Fragt das Passwort ab - bevorzugt aus der Umgebung, sonst interaktiv.

    Die Variante ueber die Umgebungsvariable ist fuer wiederholte Laeufe
    gedacht. Das Passwort niemals als Kommandozeilenargument uebergeben: es
    stuende sonst in der Shell-Historie und in der Prozessliste.
    """
    from_env = os.environ.get("BLOG_PASSWORD")
    if from_env:
        print("Passwort aus Umgebungsvariable BLOG_PASSWORD uebernommen.")
        return from_env

    password = getpass.getpass("Passwort fuer die geschuetzten Seiten: ")
    if password != getpass.getpass("Passwort wiederholen: "):
        sys.exit("Die Passwoerter stimmen nicht ueberein - abgebrochen.")

    if len(password) < 12:
        print(
            "\n  Hinweis: Das Passwort ist kuerzer als 12 Zeichen.\n"
            "  Der Ciphertext liegt oeffentlich im Repository, ein Angreifer\n"
            "  kann Kandidaten also offline durchprobieren. PBKDF2 mit 600.000\n"
            "  Iterationen verteuert das erheblich, ersetzt aber kein langes\n"
            "  Passwort. Eine Passphrase aus vier zufaelligen Woertern ist\n"
            "  deutlich sicherer als acht kryptische Zeichen.\n"
        )
    return password


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Verschluesselt die Seiten aus _protected_src/ fuer GitHub Pages.",
    )
    parser.add_argument(
        "files", nargs="*",
        help="Einzelne Dateien aus _protected_src/ (Standard: alle).",
    )
    args = parser.parse_args()

    pages = read_sources()
    if args.files:
        wanted = {Path(name).name for name in args.files}
        pages = [p for p in pages if p.path.name in wanted]

    if not pages:
        sys.exit("Keine zu verschluesselnden Dateien gefunden.")

    print(f"\n{len(pages)} Seite(n) gefunden:")
    for page in pages:
        print(f"  - {page.path.name}")
    print()

    password = ask_password()
    baseurl = read_baseurl()

    print("\nVerschluesselung laeuft:")
    for page in pages:
        process(page, password, baseurl)

    print(
        "\nFertig. Im Repository liegt jetzt nur Ciphertext.\n"
        "Naechster Schritt:\n"
        "    git add assets/protected _posts *.md\n"
        "    git commit -m \"Geschuetzte Seiten aktualisiert\"\n"
        "    git push\n"
    )


if __name__ == "__main__":
    main()
