# Porter · [Studio · follow.py](follow.py) · [Build notes 1–52](../../cad/classroom/geometry/models/porter/BUILD.md)

[Young-jun Yi, Funers](https://ev3lessons.com/RobotDesigns/instructions/Porter.pdf) · Brick Studio · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

| 7–8, 17–18 | 21–29 | 30–40 | 44 | 50 |
|---|---|---|---|---|
| ![3](../../cad/classroom/geometry/models/porter/steps/porter-reference-07.png) | ![IR](../../cad/classroom/geometry/models/porter/steps/porter-reference-25.png) | ![AA](../../cad/classroom/geometry/models/porter/steps/porter-reference-40.png) | ![44](../../cad/classroom/geometry/models/porter/steps/porter-reference-44.png) | ![50](../../cad/classroom/geometry/models/porter/steps/porter-reference-50.png) |

![6–8 · 16–18](rod.svg)

![7–8 · 17–18 · 23–29 · 44–50](joints.svg)

## Porter.rbf

```sh
python -m examples porter --build Porter.rbf
```

## EN

- 6 and 16 · Count the nine rod holes from the end nearest the grey crank pin. Put that pin in hole 2. Leave hole 1 beyond the crank.
- 7 and 17 · Use rail hole 4 from the rear, just after the two bracket pins. Keep the stud outside, the bush inside. Pass the long end of the tan pin out through thigh hole 6 from the top. Fit the short end into rod hole 7. Keep the collar between rod and thigh. Put the blue pin in thigh hole 5 with the cross pointing out.
- 8 and 18 · Use rod hole 9 for the second thigh at its hole 6. Secure the studded axle with a bush inside. After fitting the L, press the short outer link in from outside, cross hole on blue and round hole on tan. Mirror the layers on the other side. Keep the cranks opposite.

Use the 52 drawings in order. On each upright thigh the top hole is hole 1. Put black pins in hole 3 of both beams. Slide holes 2 and 4 of the outer L-beam over them, counting from its cross end. The rod pivots separately. Fit the head between the two supports, brace each side and trap the axle with two bushes.

Use the linked **Build notes** for the beacon adaptation. Numbers above refer to that sequence. The original PDF ends in remote control. This reconstruction adds inferred supports and ties. The complete model uses 233 rigid pieces plus three leads. Add two 12L axles, one 4L axle and three bushes to Home. With power off use the third thigh hole from the top for each black pin. Keep the cranks half a turn apart. Brace the head on its 7L axle. Fit each red handle from the side onto both sets of pins.

Install six AA cells before 30. For the run, support the empty tray, slide each 5L pivot out only one hole (8 mm) while holding the inner bush. Lift off the 22-piece tray. Push both pivots back through the bushes to their old positions. Keep both rails braced and the 8 mm inner tips clear of the cables. Check both bushes stay seated. Count 211 rigid parts plus three cables. Leave the EV3 aboard with Centre and Back exposed. To change cells, switch off and unplug at the EV3. Support the cart, separate the handles as in 44 and work back to 30 to free the EV3. Replace the cells and refit the rails, axle and motor before reconnecting the handles. This setup uses the AA holder only.

Route A (25 cm, medium) down the cart side away from the wheels. Take D (35 cm, large) and 4 (50 cm, infrared) outside opposite handles. Secure slack on the fixed rails. Leave soft loops at the joints, clear of the feet. Check a full crank turn and both steering extremes by hand. Fit the pads and follow Projects. Stop for any snag, slipping or lift of a large wheel.

**Finish the checks above and in Projects first. Confirm the clear metre ahead, tray off, wires slack, rollers up, cranks opposite and beacon on channel 1. Hands clear before launch. Motion can start immediately. Press Back to stop. Switch off before touching the mechanism.**

Use follow.py for simulation only. For power, install ev3-libs and ev3-models as in their READMEs. Run the command above from the models root in an empty output location. Copy Porter.rbf into a project with the LEGO EV3 Memory Browser. Check A medium, D large and 4 IR. Select Porter in File Navigation on the EV3. Hold Centre through launch, then release. The program checks motor types before motion. If it exits without walking, verify the wiring and beacon, reset and start again.

## NB

- 6 og 16 · Tell de ni hullene i stanga fra enden ved den grå sveivpinnen. Bruk hull 2. Hull 1 stikker forbi sveiva.
- 7 og 17 · Bruk hull 4 bakfra i skinna, like etter de to festepinnene. Ha knotten ut og bøssingen inn. Før den lange enden av den lysebrune pinnen utover gjennom lårhull 6 ovenfra. Sett den korte enden i hull 7 i stanga, med kragen mellom stang og lår. I lårhull 5 skal det blå krysset vende ut.
- 8 og 18 · Fest det andre låret i hull 6 mot stangas hull 9. Lås akslingen med en bøssing innenfor. Etter L-bjelken trykker du på det korte leddet utenfra, kryss på blått og rundt hull på lysebrunt. Speil på motsatt side. Hold sveivene motsatt.

Følg de 52 tegningene. Tell fra øverste hull som hull 1. Sett svarte pinner i hull 3 i begge lårbjelkene. Skyv den ytre L-bjelken på med hull 2 og 4 fra kryssenden. Stanga dreier separat. Fest hodet mellom støttene, støtt begge sider og lås akslingen med to bøssinger.

Bruk **Build notes** for oppsettet med IR-sender. Tallene viser til den serien. Originalen slutter med fjernstyring. Her er noen støtter og forbindelser tolket ut fra bildene. Hele modellen har 233 faste deler og tre kabler. Legg to 12L-akslinger, én 4L-aksling og tre bøssinger til Home-settet. Slå av strømmen. Sett de svarte pinnene i tredje hull ovenfra på lårene. Forskyv sveivene en halv omdreining. Støtt hodet på 7L-akslingen. Trykk hvert røde håndtak på pinnene i begge ender fra siden.

Sett i seks AA-batterier før 30. Støtt det tomme brettet, hold bøssingene og trekk hver 5L-aksling bare ett hull ut (8 mm). Løft av brettet med 22 deler. Skyv akslingene tilbake gjennom bøssingene. Sjekk at begge skinnene og bøssingene sitter fast og at de 8 mm lange endene går klar av kablene. Tell 211 faste deler og tre kabler. La EV3 stå i vogna med midtknappen og Tilbake frie. Ved batteribytte slår du av og kobler fra ved EV3. Støtt vogna, løsne håndtakene som i 44 og gå baklengs til 30 for å frigjøre EV3. Bytt batterier og fest skinner, aksling og motor før håndtakene. Bruk bare AA-holderen.

Før A (25 cm, mellomstor) ned langs vognsiden utenom hjulene. Før D (35 cm, stor) og 4 (50 cm, IR) utenpå hvert sitt håndtak. Fest slakk på de faste skinnene med myke buer ved leddene, unna føttene. Drei sveiven en hel runde for hånd på begge styreutslag. Monter putene og følg Prosjekter. Stopp hvis noe hekter seg, glir eller løfter et stort hjul.

**Gjør kontrollene over og i Prosjekter først. Sjekk én meter fri bane, brettet av, slakke kabler, ruller opp, sveiver motsatt og sender på kanal 1. Hold hendene unna før start. Bevegelsen kan starte straks. Stopp med Tilbake. Slå av før berøring.**

Bruk follow.py bare til simulering. Installer ev3-libs og ev3-models etter README. Kjør kommandoen over fra modellmappa med ledig filnavn Porter.rbf. Kopier Porter.rbf til et prosjekt med LEGO EV3 Memory Browser. Sjekk A mellomstor, D stor og 4 IR. Velg Porter i filene på EV3. Hold midtknappen ved start og slipp. Motorstørrelsene sjekkes før start. Ved stillstand sjekk kablene og senderen, nullstill og prøv igjen.

## RU

- 6 и 16 · Считайте девять отверстий тяги от конца возле серого штифта кривошипа. Наденьте на него отверстие 2. Первое выступает за кривошип.
- 7 и 17 · Используйте отверстие 4 с заднего конца рейки сразу за двумя штифтами крепления. Выступ снаружи, втулка внутри. Проденьте длинный конец бежевого штифта наружу через шестое отверстие бедра сверху, а короткий — в отверстие 7 тяги. Буртик остаётся между тягой и бедром. В пятое отверстие бедра вставьте синий штифт крестом наружу.
- 8 и 18 · Соедините шестое отверстие второго бедра с девятым отверстием тяги. Закрепите ось втулкой изнутри. После Г-образной балки наденьте короткую балку снаружи крестом на синий конец и круглым отверстием на бежевый. Вторую сторону соберите зеркально, кривошипы направлены противоположно.

Следуйте 52 рисункам. Верхнее отверстие бедра — отверстие 1. Вставьте чёрные штифты в отверстия 3 обеих балок. Наденьте наружную Г-образную балку отверстиями 2 и 4 от крестового конца. Тяга поворачивается отдельно. Вставьте голову между опорами, поставьте раскосы и закрепите ось двумя втулками.

Для маяка используйте **Build notes**. Номера выше относятся к этой сборке. Оригинал заканчивается дистанционным управлением. Часть опор и стяжек восстановлена по рисункам. В полной сборке 233 жёсткие детали и три кабеля. К домашнему набору добавьте две оси 12L, одну 4L и три втулки. Выключите питание. Чёрные штифты вставьте в третье отверстие бёдер сверху. Разведите кривошипы на пол-оборота. Закрепите голову на оси 7L. Наденьте каждую красную ручку сбоку сразу на оба конца.

До шага 30 установите шесть батареек AA. Перед запуском поддержите пустой поддон, придержите втулки и вытяните каждую ось 5L всего на одно отверстие (8 мм). Снимите поддон из 22 деталей. Верните оси через втулки на место. Закрепите обе балки и втулки. Уберите провода от выступающих внутрь на 8 мм концов. Остаётся 211 жёстких деталей и три кабеля. Оставьте EV3 на тележке с открытыми кнопками центра и «Назад». Для замены выключите EV3 и отключите от него кабели. Поддержите тележку, отсоедините ручки по шагу 44 и разберите узел до шага 30. Замените батарейки и установите направляющие, ось и мотор до ручек. Используйте только держатель AA.

Проложите A (25 см, средний мотор) вниз сбоку тележки вдали от колёс. D (35 см, большой мотор) и 4 (50 см, ИК) проведите снаружи по разным ручкам. Закрепите лишний провод на неподвижных балках, оставив петли у шарниров вдали от ступней. Вручную сделайте полный оборот кривошипа при обоих крайних положениях руля. Установите накладки и следуйте разделу проектов. При зацепе, проскальзывании или подъёме большого колеса остановитесь.

**Сначала выполните проверки выше и в проектах. Впереди свободный метр, поддон снят, кабели свободны, ролики вверху, кривошипы напротив друг друга, маяк на канале 1. Уберите руки до пуска. Движение может начаться сразу. Для остановки нажмите «Назад». Перед касанием выключите питание.**

Используйте follow.py только в симуляторе. Установите ev3-libs и ev3-models по README. Выполните команду выше в корне моделей со свободным именем Porter.rbf. Скопируйте Porter.rbf в проект через LEGO EV3 Memory Browser. Проверьте A средний, D большой, 4 ИК. Выберите Porter в файлах EV3. Держите центр при запуске и отпустите. Типы моторов проверяются до движения. Если робот стоит, проверьте проводку и маяк, сбросьте и повторите.

## DE

- 6 und 16 · Zähle die neun Stangenlöcher vom Ende am grauen Kurbelstift. Nutze Loch 2. Loch 1 steht über die Kurbel hinaus.
- 7 und 17 · Nutze Schienenloch 4 von hinten direkt nach den zwei Haltestiften. Noppe außen, Buchse innen. Schiebe das lange Ende des beigen Stifts durch das sechste Oberschenkelloch von oben nach außen. Stecke das kurze Ende in Stangenloch 7. Der Bund bleibt zwischen Stange und Oberschenkel. In Loch 5 zeigt das blaue Kreuz nach außen.
- 8 und 18 · Verbinde Loch 6 des zweiten Oberschenkels mit Stangenloch 9. Sichere die Achse innen mit einer Buchse. Drücke nach dem L-Balken das kurze Gelenk von außen auf, Kreuz auf Blau und Rundloch auf Beige. Baue die andere Seite spiegelbildlich, Kurbeln entgegengesetzt.

Folge den 52 Zeichnungen. Das obere Loch ist Loch 1. Stecke schwarze Stifte in Loch 3 beider Oberschenkelbalken. Schiebe den äußeren L-Balken mit Loch 2 und 4 ab dem Kreuzende auf. Die Stange dreht sich separat. Setze den Kopf zwischen die Stützen, verstrebe beide Seiten und sichere die Achse mit zwei Buchsen.

Nutze für die Sendersteuerung **Build notes**. Darauf beziehen sich die Nummern. Das Original endet mit Fernsteuerung. Einige Stützen und Verbindungen wurden aus den Bildern erschlossen. Das vollständige Modell hat 233 feste Teile und drei Kabel. Ergänze das Home-Set um zwei 12L-Achsen, eine 4L-Achse und drei Buchsen. Schalte den EV3 aus. Setze die schwarzen Oberschenkelstifte ins dritte Loch von oben. Versetze die Kurbeln um eine halbe Umdrehung. Stütze den Kopf auf der 7L-Achse. Drücke jeden roten Griff seitlich auf beide Stiftpaare.

Setze vor Schritt 30 sechs AA-Zellen ein. Halte vor der Fahrt die leere Schale, halte die Buchsen und ziehe jede 5L-Achse nur ein Loch (8 mm) heraus. Hebe die Schale mit 22 Teilen ab. Schiebe beide Achsen wieder durch die Buchsen an ihren Platz. Prüfe beide Streben und Buchsen auf festen Sitz. Halte Kabel von den 8 mm langen inneren Enden fern. Es bleiben 211 feste Teile und drei Kabel. Lass den EV3 mit zugänglicher Mittel- und Zurücktaste auf dem Wagen. Zum Wechsel ausschalten und die Stecker am EV3 lösen. Stütze den Wagen, löse die Griffe wie in 44 und gehe bis Schritt 30 zurück. Tausche die Zellen und montiere Schienen, Achse und Motor vor den Griffen. Nutze nur den AA-Halter.

Führe A (25 cm, mittel) seitlich am Wagen nach unten, weg von den Rädern. Lege D (35 cm, groß) und 4 (50 cm, IR) außen an je einem Griff entlang. Befestige lose Längen an festen Schienen mit Schlaufen an den Gelenken, fern der Füße. Drehe die Kurbel an beiden Lenkausschlägen von Hand ganz herum. Montiere die Polster und folge den Projekten. Bei Haken, Rutschen oder abhebendem großem Rad sofort stoppen.

**Prüfe zuerst alle Punkte oben und in Projekte. Ein Meter frei, Schale ab, Kabel locker, Rollen oben, Kurbeln gegenüber, Sender auf Kanal 1. Hände vor dem Start weg. Bewegung kann sofort beginnen. Mit Zurück stoppen. Vor Berührung ausschalten.**

Nutze follow.py nur zur Simulation. Installiere ev3-libs und ev3-models nach README. Führe den Befehl oben im Modellordner mit freiem Dateinamen Porter.rbf aus. Kopiere Porter.rbf mit dem LEGO EV3 Memory Browser in ein Projekt. Prüfe A mittel, D groß, 4 IR. Wähle Porter im EV3-Dateimenü. Halte die Mitteltaste beim Start gedrückt und lass sie los. Die Motorgrößen werden vor der Bewegung geprüft. Bei Stillstand Kabel und Sender prüfen, zurückstellen und erneut starten.
