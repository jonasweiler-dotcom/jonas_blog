#!/usr/bin/env python3
"""
Erzeugt die Inline-SVG-Diagramme fuer die beiden Seiten zu Bachelor- und
Masterarbeit.

Die Geometrie wird wo immer moeglich wirklich gerechnet (Voronoi, Delaunay,
Random Walk, Funktionsgraphen) und nicht nachgezeichnet - ein Diagramm, das
die Methode falsch darstellt, waere schlimmer als gar keins.

Ausgabe: _includes/svg/*.svg. Die Dateien werden von Jekyll inline in die
Seite eingefuegt, deshalb tragen die Formen CSS-Klassen (d-*) statt fester
Farben: so folgen sie dem Farbschema des Blogs.
"""

import math
import os

import numpy as np
from scipy.spatial import Delaunay, Voronoi

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "_includes", "svg")
os.makedirs(OUT, exist_ok=True)

RNG = np.random.default_rng(20250228)  # Abgabedatum der Masterarbeit als Seed


# ---------------------------------------------------------------------------
# Kleine SVG-Helfer
# ---------------------------------------------------------------------------

def svg_open(w, h, title, desc):
    """Rahmen eines SVG. role/aria sorgen dafuer, dass Screenreader den
    Titel und die Beschreibung vorlesen - das Diagramm ist damit auch ohne
    Sicht verstaendlich."""
    return (
        f'<svg class="diagram" viewBox="0 0 {w} {h}" '
        f'xmlns="http://www.w3.org/2000/svg" role="img" '
        f'aria-labelledby="t-{title[:12].replace(" ", "")}">\n'
        f'  <title>{desc}</title>\n'
    )


def svg_close():
    return "</svg>\n"


def fmt(x):
    """Kurze Zahlendarstellung - haelt die Dateien klein."""
    return f"{x:.1f}".rstrip("0").rstrip(".")


def path_from_points(points, close=False):
    d = "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in points)
    return d + (" Z" if close else "")


def text(x, y, s, cls="d-label", anchor="middle", size=None):
    extra = f' font-size="{size}"' if size else ""
    return (f'  <text class="{cls}" x="{fmt(x)}" y="{fmt(y)}" '
            f'text-anchor="{anchor}"{extra}>{s}</text>\n')


def write(name, body):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(body)
    print(f"{name}: {len(body)} Bytes")


# ===========================================================================
# BACHELORARBEIT
# ===========================================================================

def ba_graphen():
    """Vollstaendiger Graph (Curie-Weiss) neben zufaellig verduenntem Graph
    (RDCW). Gleiche Knoten, gleiche Spins - nur die Kanten verschwinden."""
    W, H = 760, 348
    n = 7
    r = 92
    out = svg_open(W, H, "graphen",
                   "Links der vollstaendige Graph des Curie-Weiss-Modells, "
                   "rechts derselbe Graph nach zufaelliger Verduennung: "
                   "ein Teil der Kanten fehlt.")

    spins = [1, -1, 1, 1, -1, 1, -1]

    def nodes(cx, cy):
        return [(cx + r * math.cos(2 * math.pi * k / n - math.pi / 2),
                 cy + r * math.sin(2 * math.pi * k / n - math.pi / 2))
                for k in range(n)]

    # Welche Kanten im rechten Graphen ueberleben: J_ij ~ Ber(p), hier p = 0.45
    keep = {(0, 1), (0, 2), (0, 5), (1, 3), (2, 4), (3, 4), (3, 6), (4, 6),
            (5, 6), (1, 6)}

    for panel, (cx, label) in enumerate([(195, "p = 1"), (565, "p &lt; 1")]):
        cy = 150
        pts = nodes(cx, cy)
        for i in range(n):
            for j in range(i + 1, n):
                alive = panel == 0 or (i, j) in keep or (j, i) in keep
                cls = "d-edge" if alive else "d-edge-gone"
                out += (f'  <line class="{cls}" x1="{fmt(pts[i][0])}" '
                        f'y1="{fmt(pts[i][1])}" x2="{fmt(pts[j][0])}" '
                        f'y2="{fmt(pts[j][1])}"/>\n')
        for (x, y), s in zip(pts, spins):
            cls = "d-spin-up" if s == 1 else "d-spin-down"
            out += (f'  <circle class="{cls}" cx="{fmt(x)}" cy="{fmt(y)}" '
                    f'r="17"/>\n')
            out += text(x, y + 5, "+1" if s == 1 else "&#8722;1",
                        cls="d-spin-label", size=13)
        out += text(cx, cy + r + 46, label, cls="d-caption-strong")

    out += text(195, 322, "Curie-Weiss: jeder mit jedem", cls="d-caption")
    out += text(565, 322, "verd\u00fcnnt: nur ein Teil der Paare", cls="d-caption")
    out += svg_close()
    write("ba-graphen.svg", out)


def ba_landschaft():
    """Energielandschaft mit zwei Taelern und dem Pass dazwischen.
    Die Kurve ist eine echte Doppelmulde, kein Freihandbogen."""
    W, H = 760, 300
    x0, x1 = 70, 690
    out = svg_open(W, H, "landschaft",
                   "Energielandschaft mit zwei Mulden: links die flachere "
                   "metastabile Mulde, rechts die tiefere stabile. Dazwischen "
                   "ein Pass, dessen Hoehe die Uebergangszeit bestimmt.")

    # f(m) = m^4 - 1.7 m^2 - 0.45 m: Doppelmulde, deutlich gekippt. Die
    # linke Mulde ist dadurch echt metastabil (ein lokales, kein globales
    # Minimum), und die Barriere dazwischen ist gross genug, um sie zu sehen.
    def f(m):
        return m ** 4 - 1.7 * m ** 2 - 0.45 * m

    ms = np.linspace(-1.45, 1.52, 260)
    ys = f(ms)
    lo, hi = ys.min(), ys.max()

    def to_px(m, y):
        px = x0 + (m + 1.45) / 2.97 * (x1 - x0)
        return px, 232 - (y - lo) / (hi - lo) * 162

    pts = [to_px(m, y) for m, y in zip(ms, ys)]
    out += f'  <path class="d-curve" d="{path_from_points(pts)}"/>\n'

    # Die drei ausgezeichneten Punkte: zwei Minima, ein Sattel.
    m_meta = ms[np.argmin(np.where(ms < 0, ys, np.inf))]
    m_stab = ms[np.argmin(np.where(ms > 0, ys, np.inf))]
    m_sad = ms[np.argmax(np.where(np.abs(ms) < 0.45, ys, -np.inf))]

    p_meta = to_px(m_meta, f(m_meta))
    p_stab = to_px(m_stab, f(m_stab))
    p_sad = to_px(m_sad, f(m_sad))

    # Aktivierungsenergie: der Hoehenunterschied, den die Kette ueberwinden muss
    out += (f'  <line class="d-guide" x1="{fmt(p_meta[0])}" y1="{fmt(p_meta[1])}" '
            f'x2="{fmt(p_sad[0] + 30)}" y2="{fmt(p_meta[1])}"/>\n')
    out += (f'  <line class="d-guide" x1="{fmt(p_sad[0])}" y1="{fmt(p_sad[1])}" '
            f'x2="{fmt(p_sad[0] + 30)}" y2="{fmt(p_sad[1])}"/>\n')
    out += (f'  <line class="d-arrow" x1="{fmt(p_sad[0] + 22)}" '
            f'y1="{fmt(p_meta[1])}" x2="{fmt(p_sad[0] + 22)}" '
            f'y2="{fmt(p_sad[1])}" marker-start="url(#tick)" '
            f'marker-end="url(#tick)"/>\n')
    out += text(p_sad[0] + 22, p_sad[1] - 18,
                "Energiebarriere", cls="d-caption-accent", anchor="middle")

    for (px, py), lbl, sub, dy in [
        (p_meta, "A", "metastabil", 34),
        (p_stab, "B", "stabil", 34),
    ]:
        out += f'  <circle class="d-node" cx="{fmt(px)}" cy="{fmt(py)}" r="10"/>\n'
        out += text(px, py + 4, lbl, cls="d-node-label", size=12)
        out += text(px, py + dy, sub, cls="d-caption")

    # Der Pass bleibt unbeschriftet: Der Doppelpfeil zeigt darauf, und die
    # Bildunterschrift nennt ihn beim Namen. Ein Label an dieser Stelle
    # kollidiert mit allem, was sonst dort steht.
    out += (f'  <circle class="d-node" cx="{fmt(p_sad[0])}" '
            f'cy="{fmt(p_sad[1])}" r="6"/>\n')

    out += text(x0 - 18, 120, "Energie", cls="d-axis", anchor="middle")
    out += ('  <defs><marker id="tick" markerWidth="6" markerHeight="6" '
            'refX="3" refY="3"><circle class="d-tick" cx="3" cy="3" r="2"/>'
            '</marker></defs>\n')
    out += svg_close()
    write("ba-landschaft.svg", out)


def ba_fehlerband():
    """alpha(p) = beta^2 (1-p) / (4p): die Breite des Fensters, in dem die
    verduennte Kapazitaet um die des Curie-Weiss-Modells liegt."""
    W, H = 760, 340
    ox, oy = 95, 255
    pw, ph = 575, 185
    out = svg_open(W, H, "fehlerband",
                   "Die Breite der Schranken faellt mit wachsender "
                   "Kantenwahrscheinlichkeit und erreicht bei p gleich eins "
                   "den Wert null.")

    beta = 1.0

    def alpha(p):
        return beta ** 2 * (1 - p) / (4 * p)

    p_min, p_max = 0.12, 1.0
    a_max = alpha(p_min)

    def to_px(p, a):
        return (ox + (p - p_min) / (p_max - p_min) * pw,
                oy - min(a, a_max) / a_max * ph)

    ps = np.linspace(p_min, p_max, 200)

    # Flaeche zwischen oberer und unterer Schranke
    upper = [to_px(p, alpha(p)) for p in ps]
    lower = [to_px(p, 0) for p in ps]
    band = path_from_points(upper) + " L " + " L ".join(
        f"{fmt(x)} {fmt(y)}" for x, y in reversed(lower)) + " Z"
    out += f'  <path class="d-band" d="{band}"/>\n'
    out += f'  <path class="d-curve" d="{path_from_points(upper)}"/>\n'

    # Achsen
    out += (f'  <line class="d-axis-line" x1="{fmt(ox)}" y1="{fmt(oy)}" '
            f'x2="{fmt(ox + pw + 12)}" y2="{fmt(oy)}"/>\n')
    out += (f'  <line class="d-axis-line" x1="{fmt(ox)}" y1="{fmt(oy)}" '
            f'x2="{fmt(ox)}" y2="{fmt(oy - ph - 12)}"/>\n')

    for p in [0.25, 0.5, 0.75, 1.0]:
        px, _ = to_px(p, 0)
        out += (f'  <line class="d-grid" x1="{fmt(px)}" y1="{fmt(oy)}" '
                f'x2="{fmt(px)}" y2="{fmt(oy + 6)}"/>\n')
        out += text(px, oy + 24, f"{p:.2f}".replace(".", ","), cls="d-tick-label")

    out += text(ox + pw / 2, oy + 52,
                "Kantenwahrscheinlichkeit p", cls="d-axis")
    out += text(ox - 42, oy - ph / 2, "\u03b1", cls="d-axis-sym")

    # Der Punkt p = 1: Schranken fallen zusammen, man ist wieder im CW-Modell
    px1, py1 = to_px(1.0, 0)
    out += f'  <circle class="d-node" cx="{fmt(px1)}" cy="{fmt(py1)}" r="7"/>\n'
    out += text(px1 - 8, py1 - 28, "p = 1: beide Schranken gleich",
                cls="d-caption-accent", anchor="end")

    out += text(ox + 150, oy - ph + 46,
                "d\u00fcnner Graph \u2014 gro\u00dfer Spielraum",
                cls="d-caption", anchor="middle")
    out += svg_close()
    write("ba-fehlerband.svg", out)


def ba_sandwich():
    """Dirichlet- und Thomsonprinzip klemmen dieselbe Groesse von oben und
    unten ein. Zeigt, warum man ohne exakte Rechnung auskommt."""
    W, H = 760, 296
    out = svg_open(W, H, "sandwich",
                   "Das Dirichletprinzip liefert eine obere, das "
                   "Thomsonprinzip eine untere Schranke. Dazwischen liegt "
                   "die gesuchte Kapazitaet.")

    cx = W / 2
    for y, label, sub, cls in [
        (66, "Dirichletprinzip", "jede Testfunktion liefert eine obere Schranke",
         "d-box-upper"),
        (152, "Kapazit\u00e4t  CAP(A, B)", "die gesuchte Gr\u00f6\u00dfe", "d-box-mid"),
        (238, "Thomsonprinzip", "jeder Einheitsfluss liefert eine untere Schranke",
         "d-box-lower"),
    ]:
        out += (f'  <rect class="{cls}" x="{fmt(cx - 290)}" y="{fmt(y - 28)}" '
                f'width="580" height="56" rx="12"/>\n')
        out += text(cx - 268, y - 2, label, cls="d-box-title", anchor="start")
        out += text(cx - 268, y + 17, sub, cls="d-caption", anchor="start")

    # Die beiden Prinzipien klemmen die Kapazitaet ein - das sagt ein
    # Ungleichungszeichen praeziser als ein Pfeil.
    for y in (116, 202):
        out += text(cx, y, "\u2265", cls="d-rel")

    out += svg_close()
    write("ba-sandwich.svg", out)


# ===========================================================================
# MASTERARBEIT
# ===========================================================================

def _poisson_points(n, lo=-1.0, hi=1.0, rng=RNG):
    return rng.uniform(lo, hi, size=(n, 2))


def ma_konstruktion():
    """Drei Schritte: Punkte -> Voronoi-Zellen -> Delaunay-Graph.
    Alles echt gerechnet, damit die Dualitaet auch wirklich stimmt."""
    W, H = 780, 300
    panel = 220
    gap = 40
    out = svg_open(W, H, "konstruktion",
                   "Drei Schritte: zuerst zufaellige Punkte, dann die "
                   "Voronoi-Zellen um jeden Punkt, schliesslich der "
                   "Delaunay-Graph, der Punkte mit benachbarten Zellen "
                   "verbindet.")

    pts = _poisson_points(26, -1, 1)
    # Randpunkte als Puffer, damit die Zellen im Bildausschnitt geschlossen sind
    pad = np.array([[x, y] for x in (-3.2, -1.6, 0, 1.6, 3.2)
                    for y in (-3.2, -1.6, 0, 1.6, 3.2)
                    if abs(x) > 1.4 or abs(y) > 1.4])
    allpts = np.vstack([pts, pad])
    vor = Voronoi(allpts)
    tri = Delaunay(allpts)

    for k, caption in enumerate([
        "1 \u2014 Punkte",
        "2 \u2014 Voronoi-Zellen",
        "3 \u2014 Delaunay-Graph",
    ]):
        ox = 25 + k * (panel + gap)
        oy = 28
        s = panel / 2.0  # Weltkoordinaten [-1,1] -> Panelbreite

        def px(p):
            return (ox + panel / 2 + p[0] * s, oy + panel / 2 - p[1] * s)

        out += (f'  <rect class="d-frame" x="{fmt(ox)}" y="{fmt(oy)}" '
                f'width="{panel}" height="{panel}" rx="10"/>\n')
        out += f'  <clipPath id="clip{k}"><rect x="{fmt(ox)}" y="{fmt(oy)}" '
        out += f'width="{panel}" height="{panel}" rx="10"/></clipPath>\n'
        out += f'  <g clip-path="url(#clip{k})">\n'

        if k >= 1:  # Voronoi-Kanten
            for (a, b) in vor.ridge_vertices:
                if a < 0 or b < 0:
                    continue
                p, q = vor.vertices[a], vor.vertices[b]
                if max(abs(p).max(), abs(q).max()) > 2.4:
                    continue
                x1, y1 = px(p)
                x2, y2 = px(q)
                out += (f'    <line class="d-voronoi" x1="{fmt(x1)}" '
                        f'y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}"/>\n')

        if k >= 2:  # Delaunay-Kanten
            edges = set()
            for simplex in tri.simplices:
                for i in range(3):
                    e = tuple(sorted((simplex[i], simplex[(i + 1) % 3])))
                    edges.add(e)
            for a, b in edges:
                p, q = allpts[a], allpts[b]
                if max(abs(p).max(), abs(q).max()) > 1.45:
                    continue
                x1, y1 = px(p)
                x2, y2 = px(q)
                out += (f'    <line class="d-delaunay" x1="{fmt(x1)}" '
                        f'y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}"/>\n')

        for p in pts:
            x, y = px(p)
            out += f'    <circle class="d-point" cx="{fmt(x)}" cy="{fmt(y)}" r="3.4"/>\n'
        out += "  </g>\n"
        out += text(ox + panel / 2, oy + panel + 28, caption,
                    cls="d-caption-strong")

    out += svg_close()
    write("ma-konstruktion.svg", out)


def ma_gitter_vs_punkt():
    """Das klassische Gitter neben dem Delaunay-Graphen: gleiche Punktdichte,
    voellig andere Geometrie. Das ist genau der Unterschied, um den es geht."""
    W, H = 760, 352
    panel = 250
    out = svg_open(W, H, "gitter",
                   "Links das regelmaessige Gitter: alle Kanten gleich lang, "
                   "jeder Punkt hat vier Nachbarn. Rechts der Delaunay-Graph: "
                   "Kantenlaengen und Nachbarzahlen schwanken.")

    # Links: Z^2
    ox, oy = 70, 34
    m = 7
    step = panel / (m - 1)
    for i in range(m):
        for j in range(m):
            x, y = ox + i * step, oy + j * step
            if i < m - 1:
                out += (f'  <line class="d-delaunay" x1="{fmt(x)}" y1="{fmt(y)}" '
                        f'x2="{fmt(x + step)}" y2="{fmt(y)}"/>\n')
            if j < m - 1:
                out += (f'  <line class="d-delaunay" x1="{fmt(x)}" y1="{fmt(y)}" '
                        f'x2="{fmt(x)}" y2="{fmt(y + step)}"/>\n')
    for i in range(m):
        for j in range(m):
            out += (f'  <circle class="d-point" cx="{fmt(ox + i * step)}" '
                    f'cy="{fmt(oy + j * step)}" r="3.6"/>\n')

    # Rechts: Delaunay mit derselben Punktzahl
    ox2 = 440
    pts = _poisson_points(m * m, -1, 1, np.random.default_rng(7))
    pad = np.array([[x, y] for x in (-3, 0, 3) for y in (-3, 0, 3)
                    if abs(x) > 1 or abs(y) > 1])
    allpts = np.vstack([pts, pad])
    tri = Delaunay(allpts)
    s = panel / 2.0

    def px2(p):
        return (ox2 + panel / 2 + p[0] * s, oy + panel / 2 - p[1] * s)

    edges = set()
    for simplex in tri.simplices:
        for i in range(3):
            edges.add(tuple(sorted((simplex[i], simplex[(i + 1) % 3]))))
    for a, b in edges:
        p, q = allpts[a], allpts[b]
        if max(abs(p).max(), abs(q).max()) > 1.02:
            continue
        x1, y1 = px2(p)
        x2, y2 = px2(q)
        out += (f'  <line class="d-delaunay" x1="{fmt(x1)}" y1="{fmt(y1)}" '
                f'x2="{fmt(x2)}" y2="{fmt(y2)}"/>\n')
    for p in pts:
        x, y = px2(p)
        out += f'  <circle class="d-point" cx="{fmt(x)}" cy="{fmt(y)}" r="3.6"/>\n'

    out += text(ox + panel / 2, oy + panel + 32, "Gitter \u2124\u00b2",
                cls="d-caption-strong")
    out += text(ox + panel / 2, oy + panel + 54,
                "jede Kante gleich lang, vier Nachbarn", cls="d-caption")
    out += text(ox2 + panel / 2, oy + panel + 32, "Delaunay-Graph",
                cls="d-caption-strong")
    out += text(ox2 + panel / 2, oy + panel + 54,
                "L\u00e4ngen und Nachbarzahl schwanken", cls="d-caption")
    out += svg_close()
    write("ma-gitter.svg", out)


def ma_skalierung():
    """Derselbe Random Walk, dreimal staerker herausgezoomt. Genau das macht
    die Skalierung X^(n)_t = (1/n) X_{n^2 t}: aus dem zackigen Weg auf dem
    Graphen wird im Limes eine Brownsche Bewegung."""
    W, H = 790, 304
    panel = 230
    gap = 12
    out = svg_open(W, H, "skalierung",
                   "Derselbe Irrweg in drei Zoomstufen. Je weiter man "
                   "herauszoomt, desto weniger sieht man den Graphen und "
                   "desto mehr aehnelt der Weg einer Brownschen Bewegung.")

    # Grosser Punktprozess, auf dem der Walk laeuft
    rng = np.random.default_rng(99)
    N = 5200
    R = 40.0
    pts = rng.uniform(-R, R, size=(N, 2))
    tri = Delaunay(pts)

    # Nachbarschaftslisten aus der Triangulierung
    indptr, indices = tri.vertex_neighbor_vertices
    start = np.argmin(np.sum(pts ** 2, axis=1))  # Punkt nahe dem Ursprung

    # Random Walk: von jedem Punkt gleichverteilt zu einem Nachbarn.
    # (Im Modell haengen die Sprungraten an den Leitfaehigkeiten; fuer das
    # Bild genuegt der unverzerrte Fall - die Aussage ist dieselbe.)
    steps = 9000
    path = np.empty((steps + 1, 2))
    cur = start
    path[0] = pts[cur]
    for t in range(steps):
        nb = indices[indptr[cur]:indptr[cur + 1]]
        cur = nb[rng.integers(len(nb))]
        path[t + 1] = pts[cur]

    for k, (nsteps, zoom, label) in enumerate([
        (110, 2.4, "n = 1"),
        (1100, 7.6, "n \u2248 3"),
        (9000, 22.0, "n \u2248 9"),
    ]):
        ox = 30 + k * (panel + gap + 20)
        oy = 30
        sub = path[:nsteps + 1]
        sc = panel / (2 * zoom)
        c0 = path[0]

        def px(p):
            return (ox + panel / 2 + (p[0] - c0[0]) * sc,
                    oy + panel / 2 - (p[1] - c0[1]) * sc)

        out += (f'  <rect class="d-frame" x="{fmt(ox)}" y="{fmt(oy)}" '
                f'width="{panel}" height="{panel}" rx="10"/>\n')
        out += (f'  <clipPath id="sclip{k}"><rect x="{fmt(ox)}" y="{fmt(oy)}" '
                f'width="{panel}" height="{panel}" rx="10"/></clipPath>\n')
        out += f'  <g clip-path="url(#sclip{k})">\n'

        # Nur im ersten Panel ist der Graph ueberhaupt noch erkennbar
        if k == 0:
            edges = set()
            for simplex in tri.simplices:
                for i in range(3):
                    edges.add(tuple(sorted((simplex[i], simplex[(i + 1) % 3]))))
            win = zoom * 1.3
            for a, b in edges:
                p, q = pts[a], pts[b]
                if (abs(p[0] - c0[0]) > win or abs(p[1] - c0[1]) > win or
                        abs(q[0] - c0[0]) > win or abs(q[1] - c0[1]) > win):
                    continue
                x1, y1 = px(p)
                x2, y2 = px(q)
                out += (f'    <line class="d-voronoi" x1="{fmt(x1)}" '
                        f'y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}"/>\n')

        # Der Weg wird auf ein halbes Pixel gerundet und von Wiederholungen
        # befreit. Ohne das waere die Datei ein halbes Megabyte gross, ohne
        # dass man im fertigen Bild einen Unterschied saehe: ein Zickzack
        # unterhalb der Pixelgroesse ist schlicht nicht darstellbar.
        screen = [(round(x), round(y)) for x, y in
                  (px(p) for p in sub)]
        thin = [screen[0]]
        for p in screen[1:]:
            if p != thin[-1]:
                thin.append(p)
        # Zwischenpunkte auf einer Geraden tragen nichts bei
        pruned = [thin[0]]
        for a, b in zip(thin[1:-1], thin[2:]):
            prev = pruned[-1]
            cross = ((a[0] - prev[0]) * (b[1] - prev[1]) -
                     (a[1] - prev[1]) * (b[0] - prev[0]))
            if abs(cross) > 1e-9:
                pruned.append(a)
        if len(thin) > 1:
            pruned.append(thin[-1])
        thin = pruned
        out += f'    <path class="d-walk" d="{path_from_points(thin)}"/>\n'
        sx, sy = px(c0)
        out += f'    <circle class="d-start" cx="{fmt(sx)}" cy="{fmt(sy)}" r="4.5"/>\n'
        out += "  </g>\n"
        out += text(ox + panel / 2, oy + panel + 28, label, cls="d-caption-strong")

    out += svg_close()
    write("ma-skalierung.svg", out)


def ma_beweisweg():
    """Die Architektur des Beweises. Hilft beim Lesen mehr als jede Formel:
    man sieht, welcher Baustein wofuer gebraucht wird."""
    W, H = 780, 430
    out = svg_open(W, H, "beweisweg",
                   "Aufbau des Beweises: aus Momentenbedingungen und "
                   "Geometrie folgen Sobolev- und Poincare-Ungleichung sowie "
                   "Energieabschaetzungen; daraus ueber die De-Giorgi-"
                   "Iteration eine Maximumschranke, daraus die Sublinearitaet "
                   "des Korrektors, die zusammen mit dem Martingal-"
                   "Grenzwertsatz den Satz ergibt.")

    boxes = [
        (0, "Annahmen", "Momente an c und 1/c, station\u00e4r-ergodischer Punktprozess"),
        (1, "Geometrie im Griff", "Voronoi-Zellen beschr\u00e4nkt, Kugeln regul\u00e4r"),
        (2, "Sobolev & Poincar\u00e9", "Norm einer Funktion \u2264 ihre Energie"),
        (3, "De-Giorgi-Iteration", "Maximumschranke f\u00fcr harmonische Funktionen"),
        (4, "Korrektor ist sublinear", "\u03c7(x)/n \u2192 0 \u2014 der harte Teil"),
        (5, "QFCLT", "reskalierter Weg \u2192 Brownsche Bewegung"),
    ]

    bw, bh = 470, 52
    cx = W / 2 - 60
    for i, title, sub in boxes:
        y = 24 + i * 68
        cls = "d-box-final" if i == len(boxes) - 1 else "d-box-step"
        out += (f'  <rect class="{cls}" x="{fmt(cx - bw / 2)}" y="{fmt(y)}" '
                f'width="{bw}" height="{bh}" rx="12"/>\n')
        out += text(cx - bw / 2 + 22, y + 22, title, cls="d-box-title",
                    anchor="start")
        out += text(cx - bw / 2 + 22, y + 40, sub, cls="d-caption", anchor="start")
        if i < len(boxes) - 1:
            out += (f'  <line class="d-arrow-down" x1="{fmt(cx)}" '
                    f'y1="{fmt(y + bh)}" x2="{fmt(cx)}" y2="{fmt(y + bh + 14)}"/>\n')

    # Der Martingal-Zweig laeuft daneben und muendet in den letzten Kasten
    bx = cx + bw / 2 + 24
    out += (f'  <rect class="d-box-side" x="{fmt(bx)}" y="{fmt(24 + 2 * 68)}" '
            f'width="155" height="52" rx="12"/>\n')
    out += text(bx + 14, 24 + 2 * 68 + 22, "Martingal-Satz", cls="d-box-title",
                anchor="start")
    out += text(bx + 14, 24 + 2 * 68 + 40, "Ergodensatz", cls="d-caption",
                anchor="start")
    out += (f'  <path class="d-arrow-down" d="M {fmt(bx + 77)} '
            f'{fmt(24 + 2 * 68 + 52)} L {fmt(bx + 77)} {fmt(24 + 5 * 68 + 26)} '
            f'L {fmt(cx + bw / 2 + 6)} {fmt(24 + 5 * 68 + 26)}" fill="none"/>\n')

    out += svg_close()
    write("ma-beweisweg.svg", out)


if __name__ == "__main__":
    ba_graphen()
    ba_landschaft()
    ba_fehlerband()
    ba_sandwich()
    ma_konstruktion()
    ma_gitter_vs_punkt()
    ma_skalierung()
    ma_beweisweg()
    print("\nfertig ->", OUT)
