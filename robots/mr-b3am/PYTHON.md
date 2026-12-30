# Measure a beam

Open [measure.py](measure.py) in Brick Studio. Switch between Python and blocks to see the same program. Choose MR B3AM in Map ports. Press Simulate with the virtual centre button selected.

On the model, hold one end of a red or white beam against the two rear tyres and press the centre button. The motor feeds the beam forward by about one hole per step, 22 steps in all. After each step the colour sensor measures reflected light. The display shows how many steps were bright, which is close to the number of holes. Use beams with at least seven holes. A shorter one stops between the front and rear tyres and has to be pushed along with the next.

**NB** Hold enden av en rød eller hvit bjelke mot de to bakre dekkene og trykk på midtknappen. Motoren skyver bjelken omtrent ett hull per trinn, 22 trinn i alt. Skjermen viser hvor mange trinn som var lyse. Tallet ligger nær antall hull. Bruk bjelker med minst sju hull.

**RU** Приставьте конец красной или белой балки к двум задним шинам и нажмите центральную кнопку. Мотор продвигает балку примерно на одно отверстие за шаг, всего 22 шага. Экран показывает, сколько шагов были светлыми. Это число близко к числу отверстий. Берите балки, в которых не меньше семи отверстий.

**DE** Halte das Ende eines roten oder weißen Trägers an die beiden hinteren Reifen und drücke die Mitteltaste. Der Motor schiebt den Träger pro Schritt etwa ein Loch weiter, insgesamt 22 Schritte. Das Display zeigt, wie viele Schritte hell waren. Die Zahl liegt nahe an der Zahl der Löcher. Nimm Träger mit mindestens sieben Löchern.

| Name | Device | Port | Lead |
|---|---|---|---|
| WHEELS | Medium motor | A | 25 cm |
| LIGHT | Colour sensor | 3 | 25 cm |

`BRIGHT` is the limit between beam and no beam. Measure a beam and the empty machine first and choose a number between the two. The step of 106° and the limit of 40 are calculated or chosen values. Nobody has tried them on a real build yet.
