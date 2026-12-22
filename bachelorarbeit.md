---
layout: thesis
title: "Warum Systeme im falschen Zustand feststecken"
subtitle: "Meine Bachelorarbeit über Metastabilität — oder: warum das Bier erst gefriert, wenn man die Flasche öffnet"
kicker: Bachelorarbeit
abschluss: "B.Sc. Wirtschaftsmathematik"
hochschule: "Universität Mannheim, Lehrstuhl Stochastik"
betreuung: "Prof. Dr. Martin Slowik, Prof. Dr. Leif Döring"
abgabe: "Januar 2022"
fachgebiet: "Stochastik, statistische Physik"
permalink: /bachelorarbeit/
pdf: /assets/pdf/bachelorarbeit.pdf
pdf_title: "Metastabiles Verhalten des Curie-Weiss Modells auf zufälligen Graphen"
pdf_info: "39 Seiten, 0,6 MB, Deutsch"
---

Stell dir vor, du holst eine Flasche Bier aus dem Gefrierfach. Sie ist flüssig.
Du drehst den Verschluss auf — und vor deinen Augen schießt Eis durch die
Flasche, in zwei Sekunden ist sie fest.

Das Bier war die ganze Zeit zu kalt. Fest wäre für es der bessere Zustand
gewesen, energetisch gesehen schon lange. Aber um fest zu werden, muss irgendwo
ein erster Kristall entstehen, und dafür fehlte der Anstoß. Also blieb es
flüssig: nicht stabil, aber auch nicht instabil. Es saß fest.

Dieser Zwischenzustand hat einen Namen, und um ihn geht meine Bachelorarbeit:
**Metastabilität**.

## Das Bild dahinter

Mathematisch denkt man sich eine Landschaft. Das System ist eine Kugel darin,
und es rollt bergab — mit einem kleinen Zittern, denn es ist Zufall im Spiel.
Zwei Mulden: eine flache und eine tiefe. Die Kugel liegt in der flachen.

<figure class="figure">
<div class="figure-scroll">
{% include svg/ba-landschaft.svg %}
</div>
<figcaption>Die Kugel liegt in A. Der Weg nach B führt über den Pass — und
den findet sie nur, wenn der Zufall sie weit genug nach oben schubst. Weil
<b>Energiebarriere</b> und Wartezeit exponentiell zusammenhängen, machen schon
kleine Unterschiede in der Höhe aus Sekunden Jahrtausende.</figcaption>
</figure>

Die spannende Frage ist nicht, *ob* die Kugel irgendwann drüben ankommt — das
tut sie, der Zufall sorgt dafür. Die Frage ist: **wie lange dauert es?**

Und das ist keine akademische Spielerei. Diamant ist nur metastabil; stabil
wäre Graphit. Dass dein Ring nicht über Nacht zu Bleistiftmine zerfällt, liegt
einzig an der Höhe des Passes dazwischen.

## Ein Modell für Magnete

Das System, an dem ich das durchgerechnet habe, ist das **Curie-Weiss-Modell**,
das einfachste brauchbare Modell für einen Magneten.

Ein Magnet besteht aus vielen kleinen Teilchen, von denen jedes eine
magnetische Ausrichtung hat — nach oben oder nach unten, in der Rechnung
+1 oder −1. Diese Ausrichtungen heißen *Spins*. Die Teilchen beeinflussen
sich gegenseitig: Nachbarn wollen gleich ausgerichtet sein. Richten sich alle
gleich aus, ist das Ding ein Magnet. Herrscht Chaos, ist es keiner.

Curie-Weiss macht dabei eine drastische Vereinfachung: **jedes Teilchen
beeinflusst jedes andere, und zwar alle gleich stark.** Das ist bequem zu
rechnen und physikalisch Unsinn. Ein Eisenatom spürt seine direkten Nachbarn,
nicht das Atom am anderen Ende des Nagels.

Also verdünnt man den Graphen: Man wirft für jedes Paar eine Münze und lässt
die Verbindung nur mit Wahrscheinlichkeit *p* bestehen. Was übrig bleibt, ist
ein zufälliger Graph — und darauf lebt das **randomly diluted
Curie-Weiss-Modell**, um das es in meiner Arbeit geht.

<figure class="figure">
<div class="figure-scroll">
{% include svg/ba-graphen.svg %}
</div>
<figcaption>Links das klassische Modell: jedes Teilchen hängt mit jedem
zusammen. Rechts dasselbe nach dem Münzwurf — ein Teil der Verbindungen ist
weg. Jeder Lauf des Experiments liefert einen anderen Graphen, und auf jedem
verhält sich das System ein bisschen anders.</figcaption>
</figure>

Das klingt nach einer kleinen Änderung, macht aber einen großen Unterschied:
Jetzt ist nicht mehr nur die Dynamik zufällig, sondern auch die Bühne, auf der
sie spielt. Man rechnet nicht mehr in *einem* Modell, sondern in unendlich
vielen auf einmal, und muss zeigen, dass fast alle davon sich ähnlich
benehmen.

<details class="detail">
<summary>Für alle, die es genau wissen wollen: das Modell in Formeln</summary>
<div class="detail-body" markdown="1">

Zustandsraum ist <span class="formula"><i>S<sub>N</sub></i> = {−1, +1}<sup><i>N</i></sup></span>, eine Spinkonfiguration
heißt σ. Der zufällige Hamiltonian lautet

<div class="formula"><i>H<sub>N</sub></i>(σ) = −(1 / <i>Np</i>) · Σ<sub><i>i</i>&lt;<i>j</i></sub> <i>J<sub>ij</sub></i> σ<sub><i>i</i></sub> σ<sub><i>j</i></sub> − <i>h</i> Σ<sub><i>i</i></sub> σ<sub><i>i</i></sub></div>

mit Kopplungen <i>J<sub>ij</sub></i>, im Standardfall unabhängig Bernoulli(<i>p</i>)-verteilt, und
externem Feld <i>h</i>. Dazu gehört das Gibbsmaß μ<sub><i>N</i></sub>(σ) = e<sup>−β<i>H<sub>N</sub></i>(σ)</sup> / <i>Z<sub>N</sub></i>.

Die Dynamik ist eine Glauber-Dynamik mit Metropolis-Raten: Pro Schritt
kippt höchstens ein Spin, und zwar mit Wahrscheinlichkeit

<div class="formula"><i>p<sub>N</sub></i>(σ, σ′) = (1/<i>N</i>) · e<sup>−β[<i>H<sub>N</sub></i>(σ′) − <i>H<sub>N</sub></i>(σ)]<sub>+</sub></sup>, &nbsp; falls ‖σ − σ′‖<sub>1</sub> = 2.</div>

Bergab geht es immer, bergauf nur manchmal — und zwar umso seltener, je
steiler. Für <i>J<sub>ij</sub></i> ∼ Bernoulli(<i>p</i>) ist das Ganze übrigens nichts anderes als
ein Ising-Modell auf einem Erdős-Rényi-Zufallsgraphen.

</div>
</details>

## Der Trick: Strom statt Wahrscheinlichkeit

Jetzt kommt der Teil, den ich am schönsten finde.

Man will wissen, wie lange die Kette von A nach B braucht. Direkt ausrechnen
kann man das nicht — der Zustandsraum hat 2<sup>N</sup> Elemente, bei
N = 300 Teilchen mehr, als das Universum Atome hat.

Stattdessen übersetzt man das Problem. Man liest den Graphen als
**elektrisches Netzwerk**: Jede Verbindung ist ein Widerstand, jeder Zustand
ein Knoten. Und dann gilt eine Entsprechung, die auf den ersten Blick wie ein
Taschenspielertrick wirkt und tatsächlich ein Satz ist: Die mittlere Zeit, die
die Kette von A nach B braucht, hängt direkt am **elektrischen Leitwert**
zwischen A und B. In der Sprache des Gebiets heißt dieser Leitwert *Kapazität*.

Der Gewinn: Für elektrische Netzwerke gibt es seit dem 19. Jahrhundert
Werkzeuge, um Leitwerte abzuschätzen, ohne sie auszurechnen. Zwei davon sind
der Kern meiner Arbeit.

<figure class="figure">
<div class="figure-scroll">
{% include svg/ba-sandwich.svg %}
</div>
<figcaption>Das <b>Dirichletprinzip</b> sagt: Rate irgendeine Spannungs­verteilung,
rechne ihre Energie aus — du bekommst garantiert eine obere Schranke. Das
<b>Thomsonprinzip</b> sagt dasselbe von unten, mit Strömen statt Spannungen. Je
besser man rät, desto enger das Sandwich. Und man muss nie exakt
rechnen.</figcaption>
</figure>

Diese beiden Prinzipien sind großzügig: Man darf *irgendetwas* einsetzen. Jede
noch so dumme Testfunktion liefert eine korrekte Schranke — nur eben eine
schlechte. Die Kunst besteht darin, gut zu raten.

Und hier liegt die eigentliche Idee der Arbeit: **Ich rate das Curie-Weiss-Modell.**
Für den vollständigen Graphen ist alles bekannt. Also setze ich dessen Lösung
in den verdünnten Fall ein und frage nur noch: Wie viel verliere ich dabei?

## Das Ergebnis

Es stellt sich heraus: erstaunlich wenig, und vor allem auf berechenbare Weise
wenig. Das Hauptresultat klemmt die Kapazität des verdünnten Modells zwischen
zwei Schranken ein, die beide dieselbe Form haben — die Curie-Weiss-Kapazität,
multipliziert mit einem Fehlerfaktor.

Die Breite dieses Fensters lässt sich in einer einzigen Zahl angeben:

<div class="formula">α = β<sup>2</sup> (1 − <i>p</i>) / (4<i>p</i>)</div>

Daran kann man alles ablesen, was einen interessiert.

<figure class="figure">
<div class="figure-scroll">
{% include svg/ba-fehlerband.svg %}
</div>
<figcaption>Je dichter der Graph, desto schärfer die Aussage. Bei <i>p</i> = 1
fehlt keine Kante mehr, α wird null, und beide Schranken fallen auf den
Curie-Weiss-Wert zusammen — das Modell ist dann ja auch wieder das alte. Nach
links hin öffnet sich das Fenster: In einem sehr dünnen Graphen kann die
Geometrie des Zufalls viel anrichten.</figcaption>
</figure>

Dazu kommt ein zweites Resultat, das mir wichtiger ist als das erste. Die obige
Aussage gilt *im Mittel über alle Zufallsgraphen*. Das ist unbefriedigend: Man
hat ja nur einen einzigen Graphen vor sich, nicht den Durchschnitt aller.

Mit einer Konzentrationsungleichung — konkret der Methode der *bounded
differences* — lässt sich die Aussage verschärfen: Die Abweichung vom
Mittelwert ist nicht nur klein, sie ist mit **exponentiell hoher
Wahrscheinlichkeit** klein. Der typische Graph verhält sich also wie der
mittlere. Ausreißer gibt es, aber sie sind so selten, dass man sie getrost
ignorieren kann.

<details class="detail">
<summary>Die beiden Sätze im Original</summary>
<div class="detail-body" markdown="1">

**Kapazitätsschranken.** Sind die <i>J<sub>ij</sub></i> unabhängig mit beschränkten zweiten
und dritten Momenten und gilt <i>N</i><sup>2</sup><i>p</i> → ∞, so folgt für disjunkte, nichtleere
A, B:

<div class="formula">−α − <i>o</i>(1) &nbsp;≤&nbsp; E[ ln( <i>Z<sub>N</sub></i> CAP(A,B) / ( <i>Z̃<sub>N</sub></i> CAP<sup>CW</sup>(A,B) ) ) ] &nbsp;≤&nbsp; α + <i>o</i>(1)</div>

mit α = β²/(4<i>p</i>²) · E[ĵ²], wobei ĵ<sub><i>ij</i></sub> = <i>J<sub>ij</sub></i> − E[<i>J<sub>ij</sub></i>] die zentrierte Kopplung ist.
Für <i>J<sub>ij</sub></i> ∼ Bernoulli(<i>p</i>) ist E[ĵ²] = <i>p</i>(1−<i>p</i>), und man landet bei der Formel
von oben.

**Konzentration.** Für jedes <i>s</i> > 0 gilt

<div class="formula">P( <i>Z<sub>N</sub></i> CAP(A,B) / ( <i>Z̃<sub>N</sub></i> CAP<sup>CW</sup>(A,B) ) ≤ e<sup>α+<i>s</i></sup>(1 + <i>o</i>(1)) ) ≥ 1 − 2 e<sup>−2<i>s</i>²/<i>c</i></sup>,</div>

und analog nach unten. Der Beweis prüft nach, dass das Vertauschen einer
einzigen Kopplung <i>J<sub>ij</sub></i> den Logarithmus der Kapazität höchstens um
<i>c<sub>k</sub></i> = ln(β / (<i>p</i>√2)) verschiebt — dann liefert die Ungleichung von McDiarmid
den Rest.

Aus beidem zusammen folgt die Aussage, auf die es eigentlich ankommt:
entsprechende Schranken an die **mittlere Übergangszeit** (*mean hitting
time*) vom metastabilen ins stabile Tal, und der Nachweis, dass das verdünnte
Modell überhaupt metastabil ist, sobald es das Curie-Weiss-Modell ist. Letzteres
ist eine Abwägung zweier Exponentialterme: Der Fehler aus der Verdünnung
wächst wie e<sup>√N</sup>, die Metastabilität des Curie-Weiss-Modells ist aber von
der Ordnung e<sup>−cN</sup>. Für großes <i>N</i> gewinnt die zweite — und genau das
musste gezeigt werden.

</div>
</details>

## Was ich daraus mitgenommen habe

Dass man harte Fragen oft nicht löst, indem man schärfer hinsieht, sondern
indem man sie in eine andere Sprache übersetzt. Die Frage „Wie lange braucht
eine Markovkette?" ist in der Sprache der Wahrscheinlichkeit kaum anzugehen.
In der Sprache der Elektrotechnik wird sie zu „Wie gut leitet dieses
Netzwerk?" — und dafür gibt es Antworten.

Die Arbeit lässt zwei Fragen offen, an denen ich mich gerne noch länger
aufgehalten hätte. Erstens: Lassen sich die Schranken verbessern, wenn man
statt der Potentialtheorie graphentheoretische Werkzeuge einsetzt? Zweitens:
Was passiert bei mehr als zwei möglichen Ausrichtungen pro Teilchen — dem
Potts-Modell — oder wenn nicht Paare, sondern Gruppen von *p* Teilchen
miteinander wechselwirken?

<div class="thesis-outro" markdown="1">

Das letzte Kapitel endet mit dem Satz: *„Vielleicht werden einige Themen in
meiner Masterarbeit diskutiert."* Es kam anders — die Masterarbeit landete bei
einer ganz anderen Frage, aber mit derselben Grundidee: ein zufälliger Graph,
ein Zufallsprozess darauf, und die Frage, wie sehr die Zufälligkeit der Bühne
das Stück verändert.

[Weiter zur Masterarbeit →]({{ '/masterarbeit/' | relative_url }})

</div>
