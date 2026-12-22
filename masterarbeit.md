---
layout: thesis
title: "Der Zufall vergisst die Landschaft"
subtitle: "Meine Masterarbeit darüber, warum ein Irrweg durch ein völlig unregelmäßiges Netz am Ende doch glatt aussieht"
kicker: Masterarbeit
abschluss: "M.Sc. Wirtschaftsmathematik"
hochschule: "Universität Mannheim, School of Business Informatics and Mathematics"
betreuung: "Prof. Dr. Martin Slowik"
abgabe: "28. Februar 2025"
fachgebiet: "Stochastik, zufällige Geometrie"
permalink: /masterarbeit/
pdf: /assets/pdf/masterarbeit.pdf
pdf_title: "Invariance Principles for Random Walks on Delaunay Triangulations"
pdf_info: "50 Seiten, 1,5 MB, Englisch"
---

Es gibt ein Ergebnis in der Wahrscheinlichkeitstheorie, das so robust ist, dass
es fast langweilig wirkt: Wenn jemand betrunken durch ein Straßennetz läuft und
an jeder Kreuzung würfelt, wohin es weitergeht, dann sieht sein Weg — weit
genug weg betrachtet — immer gleich aus. Nicht ähnlich. **Gleich.** Es ist eine
Brownsche Bewegung, dasselbe Gekritzel, das auch Pollenkörner in Wasser
beschreiben und Aktienkurse in Modellen.

Das gilt für das Schachbrettmuster von Manhattan. Es gilt auch, wenn die
Straßen unterschiedlich gut begehbar sind. Die Frage meiner Masterarbeit war:
**Gilt es auch, wenn das Straßennetz selbst komplett unregelmäßig ist?**

## Warum das nicht offensichtlich ist

In der klassischen Theorie sitzen die Punkte auf einem Gitter. Jeder Punkt hat
vier Nachbarn, jede Kante ist gleich lang, nur die Durchlässigkeit der Kanten —
die *Leitfähigkeit* — ist zufällig. Das Modell heißt *Random Conductance Model*
und ist gut verstanden.

Nur sieht so keine echte Struktur aus. Kein poröses Gestein, kein Schaum, kein
Zellgewebe, kein Mobilfunknetz. In all diesen Fällen sitzen die Punkte selbst
schon unregelmäßig im Raum.

<figure class="figure">
<div class="figure-scroll">
{% include svg/ma-gitter.svg %}
</div>
<figcaption>Dieselbe Anzahl Punkte, zweimal verbunden. Links hat jeder Punkt
genau vier Nachbarn und jede Kante dieselbe Länge. Rechts schwankt beides: Es
gibt Punkte mit drei Nachbarn und solche mit neun, sehr kurze Kanten und sehr
lange. Beides ist in der Rechnung ein Problem — lange Kanten bremsen den Weg
aus, dichte Nester beschleunigen ihn.</figcaption>
</figure>

Man wirft also die Punkte zufällig in den Raum, mit einem **Punktprozess**, und
muss sie erst einmal sinnvoll verbinden. Das geht so: Jeder Punkt bekommt das
Gebiet zugeschlagen, das ihm näher liegt als jedem anderen Punkt — seine
*Voronoi-Zelle*. Und zwei Punkte heißen benachbart, wenn ihre Zellen
aneinandergrenzen. Dieses Netz heißt **Delaunay-Triangulierung**.

<figure class="figure">
<div class="figure-scroll">
{% include svg/ma-konstruktion.svg %}
</div>
<figcaption>Aus Punkten werden Reviere, aus benachbarten Revieren wird ein
Graph. Der Reiz dieser Konstruktion: Sie braucht keine willkürliche
Entscheidung darüber, wer mit wem verbunden wird — die Geometrie legt es
fest.</figcaption>
</figure>

Auf diesem Netz läuft nun ein Teilchen. Es springt von Punkt zu Punkt, mit
Raten, die an den Kanten hängen — nahe Nachbarn werden häufiger besucht als
ferne, und zusätzlich trägt jede Kante eine zufällige Leitfähigkeit.

## Was genau zu zeigen war

Das Ziel ist ein **quenched functional central limit theorem**, kurz QFCLT.
Die drei Wörter sind alle wichtig:

*Functional* heißt: Es konvergiert nicht bloß eine Zahl, sondern der ganze
Weg als Kurve.

*Central limit theorem* heißt: Der Grenzwert ist eine Brownsche Bewegung — die
Verallgemeinerung des zentralen Grenzwertsatzes auf Prozesse.

*Quenched* ist der schwierige Teil. Es bedeutet: Die Aussage gilt nicht im
Mittel über alle möglichen Netze, sondern für **fast jedes einzelne, fest
vorgegebene Netz**. Man friert die Zufallsgeometrie ein und lässt nur noch das
Teilchen würfeln. Das ist die praktisch relevante Variante — man hat ja immer
nur ein Stück Gestein vor sich, nicht den Durchschnitt aller Gesteine. Und es
ist die deutlich härtere.

<figure class="figure">
<div class="figure-scroll">
{% include svg/ma-skalierung.svg %}
</div>
<figcaption>Derselbe Weg in drei Zoomstufen. Links sieht man noch
jede einzelne Kante, rechts nur noch die Form. Genau das leistet die
Reskalierung <i>X</i><sup>(<i>n</i>)</sup> = (1/<i>n</i>)·<i>X</i> auf <i>n</i>²-fach
gedehnter Zeit: Die Geometrie verschwindet, übrig bleibt die Brownsche
Bewegung. Dass dabei nichts Wesentliches verloren geht, ist der
Satz.</figcaption>
</figure>

## Der Korrektor, oder: warum man das Problem erst krummbiegen muss

Der Beweis läuft über einen Umweg, der typisch ist für dieses Gebiet und den
ich beim ersten Lesen für einen Taschenspielertrick hielt.

Das Problem: Der Weg des Teilchens ist **kein Martingal**. Ein Martingal ist
ein Prozess ohne Drift — im Mittel bleibt er, wo er ist. Für Martingale gibt es
fertige Grenzwertsätze, die direkt eine Brownsche Bewegung liefern. Unser Weg
hat aber eine Drift, und zwar eine, die von der lokalen Geometrie abhängt: An
einer Stelle mit vielen nahen Nachbarn links und wenigen rechts zieht es das
Teilchen nach links.

Die Idee ist nun, nicht den Prozess zu ändern, sondern das Koordinatensystem.
Man sucht eine Funktion χ — den **Korrektor** —, die genau diese Drift
wegrechnet, so dass

<div class="formula"><i>M<sub>t</sub></i> = <i>X<sub>t</sub></i> − χ(ω, <i>X<sub>t</sub></i>)</div>

ein Martingal ist. Für das Martingal greift die fertige Theorie, und man ist
fast am Ziel.

Fast. Denn jetzt steht man vor der entscheidenden Frage: Hat man durch das
Krummbiegen die Antwort verfälscht? Der Korrektor darf nicht zu groß werden —
sonst beschreibt das Martingal am Ende etwas anderes als den ursprünglichen
Weg. Was man braucht, heißt **Sublinearität**:

<div class="formula">lim<sub><i>n</i>→∞</sub> max<sub>|<i>x</i>|≤<i>n</i></sub> |χ(ω, <i>x</i>)| / <i>n</i> = 0</div>

Der Korrektor darf wachsen, nur eben langsamer als der Abstand selbst. Dann
verschwindet er beim Herauszoomen, und was man am Martingal abliest, gilt auch
für den Weg.

Dieser Nachweis ist der Kern der Arbeit, und er ist der Grund, warum sie fünfzig
Seiten lang ist statt fünfzehn.

## Der Werkzeugkasten

<figure class="figure">
<div class="figure-scroll">
{% include svg/ma-beweisweg.svg %}
</div>
<figcaption>Der Aufbau des Beweises. Der linke Strang ist die eigentliche
Arbeit; der Martingal-Grenzwertsatz rechts ist vorhandene Theorie, die am Ende
nur noch andocken muss.</figcaption>
</figure>

Die Strategie, die Sublinearität zu zeigen, kommt aus der Analysis partieller
Differentialgleichungen und heißt **De-Giorgi-Iteration**. Grob gesagt zeigt
man: Wer viel Fläche über einem Schwellenwert hat, braucht dafür Energie. Hat
man die Energie im Griff, lässt sich der Schwellenwert schrittweise nach unten
schrauben, bis man eine Schranke an das Maximum in der Hand hält.

Dafür braucht die Iteration zwei Zutaten, und beide gab es in dieser Form für
Punktprozesse noch nicht:

**Eine Sobolev-Ungleichung.** Sie beschränkt die Größe einer Funktion durch
ihre Energie. Im Gitter ist sie Standard. Auf dem Punktprozess musste ich sie
erst bauen, und zwar über einen Umweg durch den stetigen Raum: Man setzt die
Funktion, die nur auf den Punkten definiert ist, konstant auf die ganze
Voronoi-Zelle fort. Dadurch wird aus ihr eine Funktion auf dem ℝ<sup>d</sup>,
für die es die klassische Sobolev-Ungleichung für Funktionen beschränkter
Variation gibt — und die lässt sich zurückübersetzen.

**Energieabschätzungen und eine Maximalungleichung**, die kontrollieren, wie
stark eine harmonische Funktion auf dem Netz überhaupt schwanken kann.

An dieser Stelle rächt sich die Geometrie zum ersten Mal richtig. Im Gitter hat
jede Zelle das Volumen 1, und das Volumen taucht in keiner Rechnung auf. Auf
dem Punktprozess schwanken die Zellvolumina, und sie stehen plötzlich überall:
in den Normen, in den Ungleichungen, in den Konstanten. Ein erheblicher Teil
der Arbeit besteht darin, zu zeigen, dass diese Volumina nicht beliebig groß
werden — dass es also keine riesigen leeren Gebiete gibt, in denen ein
einzelner Punkt ein ganzes Stadtviertel beherrscht.

<details class="detail">
<summary>Der Hauptsatz und seine Voraussetzungen</summary>
<div class="detail-body" markdown="1">

**Das Modell.** Ein stationärer, ergodischer Punktprozess im ℝ<sup><i>d</i></sup>
erzeugt über die Voronoi-Zerlegung die Delaunay-Triangulierung (<i>V</i>, <i>E</i>). Auf
den Kanten sitzen zufällige Leitfähigkeiten <i>c</i><sub>ω</sub>. Der Prozess ist die
reversible Markovkette in stetiger Zeit mit Generator

<div class="formula">(<i>L</i><sup>ω</sup><i>f</i>)(<i>x</i>) = Σ<sub><i>y</i>∼<i>x</i></sub> <i>c</i><sub>ω</sub>({<i>x</i>,<i>y</i>}) · ( <i>f</i>(<i>y</i>) − <i>f</i>(<i>x</i>) ) / |<i>y</i> − <i>x</i>|<sup>2</sup></div>

Der Nenner |<i>y</i>−<i>x</i>|² ist die Stelle, an der sich dieses Modell vom Gitterfall
unterscheidet: Im Gitter ist er konstant gleich 1, hier ist er zufällig.

**Satz.** Sei <i>d</i> ≥ 2. Unter den Momentenbedingungen

<div class="formula">E[ <i>c</i><sub>ω</sub>(<i>e</i>)<sup><i>p</i></sup> ] &lt; ∞ &nbsp;und&nbsp; E[ (1/<i>c</i><sub>ω</sub>(<i>e</i>))<sup><i>q</i></sup> ] &lt; ∞ &nbsp;mit&nbsp; 1/<i>p</i> + 1/<i>q</i> &lt; 2/<i>d</i></div>

sowie einer Bedingung an den Punktprozess, die große leere Gebiete
ausschließt, gilt der QFCLT: Für P-fast jede Umgebung ω konvergiert

<div class="formula"><i>X</i><sup>(<i>n</i>)</sup><sub><i>t</i></sub> = (1/<i>n</i>) <i>X</i><sub><i>n</i>²<i>t</i></sub></div>

in Verteilung gegen eine Brownsche Bewegung mit **deterministischer und
nicht-entarteter** Kovarianzmatrix Σ².

Die beiden Adjektive am Ende tragen die ganze Aussage. *Deterministisch* heißt:
Das Grenzverhalten hängt nicht davon ab, welches Netz man erwischt hat — der
Zufall der Geometrie mittelt sich vollständig heraus. *Nicht-entartet* heißt:
Es bleibt in jede Richtung Bewegung übrig; der Prozess kollabiert nicht auf
einen Punkt oder eine Gerade.

Die Bedingung 1/<i>p</i> + 1/<i>q</i> &lt; 2/<i>d</i> ist der Preis für die Allgemeinheit. Sie
verbietet, dass gleichzeitig sehr gut und sehr schlecht leitende Kanten zu
häufig sind. Ob sie optimal ist, ist offen — im Gitterfall ist das eine
Frage, an der seit Jahren gearbeitet wird.

</div>
</details>

## Was offen bleibt

Zwei Dinge, die mich bis heute interessieren.

Erstens die Momentenbedingung. Sie ist hinreichend, aber mit ziemlicher
Sicherheit nicht notwendig. Wo genau die Grenze verläuft, ab der die Brownsche
Bewegung im Limes verschwindet, weiß man nicht einmal im Gitterfall
abschließend.

Zweitens der **lokale Grenzwertsatz**. Der Satz hier sagt etwas über die Form
des Weges im Großen. Ein lokaler Grenzwertsatz würde mehr sagen: wie
wahrscheinlich es ist, dass das Teilchen zu einem bestimmten Zeitpunkt an einem
bestimmten Ort ist. Das ist die stärkere und für Anwendungen interessantere
Aussage — und auf Punktprozessen offen.

<div class="thesis-outro" markdown="1">

Zwischen Bachelor- und Masterarbeit liegen drei Jahre, zwei sehr
unterschiedliche Fragen und derselbe Betreuer. Was beide verbindet, ist eine
Beobachtung, die mich seitdem nicht loslässt: Zufällige Strukturen sind im
Kleinen chaotisch und im Großen überraschend berechenbar. Man muss nur weit
genug weggehen.

[Zurück zur Bachelorarbeit →]({{ '/bachelorarbeit/' | relative_url }})

</div>
