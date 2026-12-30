# Measure a beam

Open [measure.py](measure.py) in Brick Studio. Switch between Python and blocks to see the same program. Choose MR. B3AM in Map ports. Press Simulate with the virtual centre button selected.

On the model, hold one end of the red 11L beam that is left over against the two rear tyres and press the centre button. The motor feeds the beam forward by about one hole per step, 22 steps in all. After each step the colour sensor measures reflected light. The display shows how many steps were bright, which is close to the number of holes. Use beams with at least seven holes. A shorter one stops between the front and rear tyres and has to be pushed along with the next.

For other lengths, take the spare black beams. After this build set 31313 leaves one 7L, two 9L, one 13L and two 15L. They reflect too little light for the limit of 40. Try taping a strip of thin white paper along the side that faces the EV3. The guides leave little room, so use one layer. If the beam still sticks, measure a black beam without paper and the empty machine and set `BRIGHT` between the two.

**NB** Hold enden av den røde 11L-bjelken som er til overs, mot de to bakre dekkene og trykk på midtknappen. Motoren skyver bjelken omtrent ett hull per trinn, 22 trinn i alt. Skjermen viser hvor mange trinn som var lyse. Tallet ligger nær antall hull. Bruk bjelker med minst sju hull. Til andre lengder tar du de svarte bjelkene som er til overs, én 7L, to 9L, én 13L og to 15L. Prøv å teipe en stripe tynt hvitt papir langs siden som vender mot EV3, bare ett lag. Setter bjelken seg fast, måler du en svart bjelke uten papir og den tomme maskinen og setter `BRIGHT` mellom de to tallene.

**RU** Приставьте конец оставшейся красной балки 11L к двум задним шинам и нажмите центральную кнопку. Мотор продвигает балку примерно на одно отверстие за шаг, всего 22 шага. Экран показывает, сколько шагов были светлыми. Это число близко к числу отверстий. Берите балки, в которых не меньше семи отверстий. Для других длин подойдут оставшиеся чёрные балки: одна 7L, две 9L, одна 13L и две 15L. Попробуйте приклеить скотчем полоску тонкой белой бумаги вдоль стороны, обращённой к EV3, в один слой. Если балка застревает, измерьте чёрную балку без бумаги и пустую машину и выберите для `BRIGHT` число между ними.

**DE** Halte das Ende des übrigen roten 11L-Trägers an die beiden hinteren Reifen und drücke die Mitteltaste. Der Motor schiebt den Träger pro Schritt etwa ein Loch weiter, insgesamt 22 Schritte. Das Display zeigt, wie viele Schritte hell waren. Die Zahl liegt nahe an der Zahl der Löcher. Nimm Träger mit mindestens sieben Löchern. Für andere Längen nimm die übrigen schwarzen Träger, einen 7L, zwei 9L, einen 13L und zwei 15L. Klebe versuchsweise einen Streifen dünnes weißes Papier längs auf die Seite, die zum EV3 zeigt, nur eine Lage. Klemmt der Träger, miss einen schwarzen Träger ohne Papier und die leere Maschine und setze `BRIGHT` dazwischen.

| Name | Device | Port | Lead |
|---|---|---|---|
| WHEELS | Medium motor | A | 25 cm |
| LIGHT | Colour sensor | 3 | 25 cm |

`BRIGHT` is the limit between beam and no beam. Measure a beam and the empty machine first and choose a number between the two. The step of 106° and the limit of 40 are calculated or chosen values. Nobody has tried them on a real build yet.
