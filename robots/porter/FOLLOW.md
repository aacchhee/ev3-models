# Porter · [Studio · follow.py](follow.py) · [Build notes 1–52](../../cad/classroom/geometry/models/porter/BUILD.md)

[Young-jun Yi, Funers](https://ev3lessons.com/RobotDesigns/instructions/Porter.pdf) · Brick Studio · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

| 7–8, 17–18 | 21–29 | 30–40 | 44 | 50 |
|---|---|---|---|---|
| ![3](../../cad/classroom/geometry/models/porter/steps/porter-reference-07.png) | ![IR](../../cad/classroom/geometry/models/porter/steps/porter-reference-25.png) | ![AA](../../cad/classroom/geometry/models/porter/steps/porter-reference-40.png) | ![44](../../cad/classroom/geometry/models/porter/steps/porter-reference-44.png) | ![50](../../cad/classroom/geometry/models/porter/steps/porter-reference-50.png) |

![6–8 · 16–18](rod.svg)

![7–8 · 17–18 · 23–29 · 44–50](joints.svg)

![50 · 2 × 5L · 8 mm](porter-pivots.png)

![42 · A · 52 · D](setup.svg)

![52](porter-ready.png)

![39 · 51–52](fit.svg)

![A · D · 4](leads.svg)

![A · D · 4](porter-ends.png)

![EV3](porter-sockets.png)

## Change the batteries

| 1 ↓ | 2 ↓ | 3 · AA |
|---|---|---|
| ![1](porter-service.png) | ![2](porter-pins.png) | ![3](porter-lid.png) |

## Porter.rbf

```sh
python -m examples porter --build Porter.rbf
```

## EN

- 6 and 16 · Count the nine rod holes from the end nearest the grey crank pin. Put that pin in hole 2. Leave hole 1 beyond the crank.
- 7 and 17 · Use rail hole 4 from the rear, just after the two bracket pins. Keep the stud outside, the bush inside. Pass the long end of the tan pin out through thigh hole 6 from the top. Fit the short end into rod hole 7. Keep the collar between rod and thigh. Put the blue pin in thigh hole 5 with the cross pointing out.
- 8 and 18 · Use rod hole 9 for the second thigh at its hole 6. Secure the studded axle with a bush inside. After fitting the L, press the short outer link in from outside, cross hole on blue and round hole on tan. Mirror the layers on the other side. Keep the cranks opposite.

For the beacon follow 1–45, then 50–52. Omit the tray. Fit both 5L axles and red bushes. On each upright thigh the top hole is hole 1. Put black pins in hole 3 of both beams. Slide holes 2 and 4 of the outer L-beam over them, counting from its cross end. The rod pivots separately. Fit the head between the two supports, brace each side and trap the axle with two bushes.

Use the linked **Build notes** for the beacon adaptation. Numbers above refer to that sequence. The original PDF ends in remote control. This reconstruction adds inferred supports and ties. The complete model uses 234 rigid pieces plus three leads. Add two 12L axles, one 4L axle and three bushes to Home. With power off use the third thigh hole from the top for each black pin. Keep the cranks half a turn apart. Brace the head on its 7L axle. Fit each red handle from the side onto both sets of pins.

Fit the charged pack or six AA cells at 30. Follow 34 for the spacer. If already fitted, support the empty tray, slide each 5L pivot out only one hole (8 mm) while holding the inner bush. Lift off the 22-piece tray. Push both pivots back through the bushes to their old positions. Keep both rails braced and the 8 mm inner tips clear of the cables. Check both bushes stay seated. Count 212 rigid parts plus three cables. Leave the EV3 aboard with Centre and Back exposed.

Charge on the cart below 1–4. For AA, switch off. Support both halves. Unclip A at the motor. Pull the wheel and motor unit straight down off the four blue pins as one piece. Slide off the 7L beam. Change the cells and reverse the steps.

Take A (25 cm, medium) down inside the rail. Clip it into the rear-facing socket under the EV3. Avoid the wheels. Take D (35 cm, large) and 4 (50 cm, infrared) outside opposite handles. Secure slack on the fixed rails. Leave soft loops at the joints, clear of the feet. Check a full crank turn and both steering extremes by hand. Fit the pads and follow Projects. Stop for any snag, slipping or lift of a large wheel. Match each plug catch to the slot. Use soft ties on fixed rails. Keep the buttons, display, USB and charger clear. Tuck loop A and both ties inside the rail.

Each sole totals 6 mm with the plate, rubber and tape. Stick a soft foam disc (12 mm across, 4 mm thick) on the outside of each small hub. Centre it over the pin. Under each foot bridge the two black beams with a firm rubber sole, 22 mm across, 20 mm along and 6 mm thick including the plate and tape. Start 10 mm ahead of the rear blue pin centre. Both toes face the cart. Use removable tape. Reject loose pads.

Ask an adult for two flat, stiff plastic plates, 22 × 20 × 1.5 mm with smooth edges. Put one between each foot and its rubber. Use 4.5 mm for rubber and tape together. Keep the 6 mm beyond the last hole flat under load. Mark the wheel axle and check progress after a whole crank turn. The first step can go backwards.

Power off. Rollers up, both cranks parallel to the long red handles. Looking towards the cart, the right crank points back and the left forward. Test A at ±87° by hand. Turn D once at each limit. The lower pad must rub without lifting a wheel. Reset to the drawing. Clear a metre. Channel 1 at head height, 60 cm ahead.

Use Model files → follow.py → Open code only to simulate. It checks between moves. For powered use, install Python, ev3-libs and ev3-models on a computer as in the READMEs. Run the command above in the models folder. Transfer Porter.rbf with the LEGO EV3 Memory Browser.

Start Porter. On orange, hold Centre for half a second and release within 4 s. If already held, release it. On green, move clear within 1 s. Press Back for any fault. The EV3 checks during each stroke. A missing reading stops the run. A flicker shorter than a fresh reading may be invisible. Mark the axle. Reject travel over 7 cm after switch-off. Switch off before resetting.

## NB

- 6 og 16 · Tell de ni hullene i stanga fra enden ved den grå sveivpinnen. Bruk hull 2. Hull 1 stikker forbi sveiva.
- 7 og 17 · Bruk hull 4 bakfra i skinna, like etter de to festepinnene. Ha knotten ut og bøssingen inn. Før den lange enden av den lysebrune pinnen utover gjennom lårhull 6 ovenfra. Sett den korte enden i hull 7 i stanga, med kragen mellom stang og lår. I lårhull 5 skal det blå krysset vende ut.
- 8 og 18 · Fest det andre låret i hull 6 mot stangas hull 9. Lås akslingen med en bøssing innenfor. Etter L-bjelken trykker du på det korte leddet utenfra, kryss på blått og rundt hull på lysebrunt. Speil på motsatt side. Hold sveivene motsatt.

For senderen, følg 1–45 og så 50–52. Utelat brettet. Monter begge 5L-akslene og de røde bøssingene. Tell fra øverste hull som hull 1. Sett svarte pinner i hull 3 i begge lårbjelkene. Skyv den ytre L-bjelken på med hull 2 og 4 fra kryssenden. Stanga dreier separat. Fest hodet mellom støttene, støtt begge sider og lås akslingen med to bøssinger.

Bruk **Build notes** for oppsettet med IR-sender. Tallene viser til den serien. Originalen slutter med fjernstyring. Her er noen støtter og forbindelser tolket ut fra bildene. Hele modellen har 234 faste deler og tre kabler. Legg to 12L-akslinger, én 4L-aksling og tre bøssinger til Home-settet. Slå av strømmen. Sett de svarte pinnene i tredje hull ovenfra på lårene. Forskyv sveivene en halv omdreining. Støtt hodet på 7L-akslingen. Trykk hvert røde håndtak på pinnene i begge ender fra siden.

Sett inn det ladede batteriet eller seks AA-batterier i trinn 30. Følg 34 for avstandsbjelken. Er brettet allerede på, støtt det tomme brettet, hold bøssingene og trekk hver 5L-aksling bare ett hull ut (8 mm). Løft av brettet med 22 deler. Skyv akslingene tilbake gjennom bøssingene. Sjekk at begge skinnene og bøssingene sitter fast og at de 8 mm lange endene går klar av kablene. Tell 212 faste deler og tre kabler. La EV3 stå i vogna med midtknappen og Tilbake frie.

Lad på vogna under 1–4. For AA, slå av. Støtt begge deler. Koble fra A ved motoren. Trekk hjul og motor samlet rett ned fra de fire blå pinnene. Ta av 7L-bjelken. Bytt celler og sett alt tilbake i motsatt rekkefølge.

Før A (25 cm, mellomstor) ned på innsiden av skinnen og inn i kontakten som vender bakover under EV3. Unngå hjulene. Før D (35 cm, stor) og 4 (50 cm, IR) utenpå hvert sitt håndtak. Fest slakk på de faste skinnene med myke buer ved leddene, unna føttene. Drei sveiven en hel runde for hånd på begge styreutslag. Monter putene og følg Prosjekter. Stopp hvis noe hekter seg, glir eller løfter et stort hjul. Rett låsetappen mot sporet. Bruk myke bånd på faste skinner. Hold knapper, skjerm, USB og ladekontakt fri. Legg løkke A og begge festene på innsiden av skinnen.

Hver såle er 6 mm med plate, gummi og teip. Fest en myk skumskive (12 mm i diameter, 4 mm tykk) midt over pinnen utenpå hvert lite nav. Fest en fast gummisåle under begge svarte bjelker på hver fot. Den skal være 22 mm bred, 20 mm lang og 6 mm tykk med plate og teip. Begynn 10 mm foran midten av den bakre blå pinnen. Tærne peker mot vogna. Bruk avtakbar teip. Stopp hvis noe løsner.

Be en voksen om to stive plastplater på 22 × 20 × 1,5 mm med glatte kanter. Legg én mellom hver fot og gummien. Bruk 4,5 mm til gummi og teip til sammen. De 6 mm foran siste hull skal holde seg flate under belastning. Merk hjulakselen og sjekk fremdriften etter en hel omdreining. Første skritt kan gå bakover.

Slå av. Ruller opp, sveivene parallelt med de lange røde håndtakene. Se mot vogna. Høyre sveiv peker bakover, venstre fremover. Prøv A ved ±87° for hånd. Drei D én runde på hver side. Den nedre puten skal subbe uten at et hjul løftes. Still tilbake som vist. Rydd en meter. Kanal 1 i hodehøyde, 60 cm foran.

Bruk Modellfiler → follow.py → Åpne kode bare til simulering. Den sjekker mellom bevegelsene. For kjøring, installer Python, ev3-libs og ev3-models på en datamaskin som i README. Kjør kommandoen over i modellmappen. Overfør Porter.rbf med LEGO EV3 Memory Browser.

Start Porter. Ved oransje lys, hold midtknappen inne i et halvt sekund og slipp innen 4 s. Holder du den inne, bare slipp. Ved grønt lys, trekk hånden unna innen 1 s. Trykk Tilbake ved feil. EV3 sjekker under hvert skritt. Én manglende måling stanser turen. Et kortere blink kan gå ubemerket. Merk akslingen. Stopp forsøket hvis den går mer enn 7 cm etter at senderen slås av. Slå av før nullstilling.

## RU

- 6 и 16 · Считайте девять отверстий тяги от конца возле серого штифта кривошипа. Наденьте на него отверстие 2. Первое выступает за кривошип.
- 7 и 17 · Используйте отверстие 4 с заднего конца рейки сразу за двумя штифтами крепления. Выступ снаружи, втулка внутри. Проденьте длинный конец бежевого штифта наружу через шестое отверстие бедра сверху, а короткий — в отверстие 7 тяги. Буртик остаётся между тягой и бедром. В пятое отверстие бедра вставьте синий штифт крестом наружу.
- 8 и 18 · Соедините шестое отверстие второго бедра с девятым отверстием тяги. Закрепите ось втулкой изнутри. После Г-образной балки наденьте короткую балку снаружи крестом на синий конец и круглым отверстием на бежевый. Вторую сторону соберите зеркально, кривошипы направлены противоположно.

Для маяка выполните шаги 1–45, затем 50–52. Пропустите поддон. Поставьте обе оси 5L и красные втулки. Верхнее отверстие бедра — отверстие 1. Вставьте чёрные штифты в отверстия 3 обеих балок. Наденьте наружную Г-образную балку отверстиями 2 и 4 от крестового конца. Тяга поворачивается отдельно. Вставьте голову между опорами, поставьте раскосы и закрепите ось двумя втулками.

Для маяка используйте **Build notes**. Номера выше относятся к этой сборке. Оригинал заканчивается дистанционным управлением. Часть опор и стяжек восстановлена по рисункам. В полной сборке 234 жёсткие детали и три кабеля. К домашнему набору добавьте две оси 12L, одну 4L и три втулки. Выключите питание. Чёрные штифты вставьте в третье отверстие бёдер сверху. Разведите кривошипы на пол-оборота. Закрепите голову на оси 7L. Наденьте каждую красную ручку сбоку сразу на оба конца.

На шаге 30 установите заряженный аккумулятор или шесть батареек AA. На шаге 34 поставьте балку-проставку. Если поддон уже установлен, поддержите пустой поддон, придержите втулки и вытяните каждую ось 5L всего на одно отверстие (8 мм). Снимите поддон из 22 деталей. Верните оси через втулки на место. Закрепите обе балки и втулки. Уберите провода от выступающих внутрь на 8 мм концов. Остаётся 212 жёстких деталей и три кабеля. Оставьте EV3 на тележке с открытыми кнопками центра и «Назад».

Заряжайте на тележке под портами 1–4. Для замены AA выключите питание. Поддерживайте обе части. Отключите A у мотора. Стяните блок колёс с мотором с четырёх синих штифтов строго вниз. Снимите балку 7L. Замените батарейки и соберите в обратном порядке.

Проведите A (25 см, средний мотор) вниз с внутренней стороны балки. Вставьте в гнездо под EV3, обращённое назад. Не касайтесь колёс. D (35 см, большой мотор) и 4 (50 см, ИК) проведите снаружи по разным ручкам. Закрепите лишний провод на неподвижных балках, оставив петли у шарниров вдали от ступней. Вручную сделайте полный оборот кривошипа при обоих крайних положениях руля. Установите накладки и следуйте разделу проектов. При зацепе, проскальзывании или подъёме большого колеса остановитесь. Совместите защёлку штекера с пазом. На неподвижных балках используйте мягкие завязки. Оставьте открытыми кнопки, экран, USB и гнездо зарядки. Спрячьте петлю A и обе завязки с внутренней стороны балки.

Толщина подошвы с пластиной, резиной и лентой составляет 6 мм. Приклейте снаружи каждой маленькой ступицы мягкий диск диаметром 12 мм и толщиной 4 мм. Центр над штифтом. Под обе чёрные балки каждой стопы приклейте плотную резину шириной 22 мм, длиной 20 мм и толщиной 6 мм вместе с пластиной и съёмной лентой. Начните в 10 мм перед центром заднего синего штифта. Носки направлены к тележке. Проверьте крепление.

Попросите взрослого подготовить две жёсткие пластиковые пластинки 22 × 20 × 1,5 мм с гладкими краями. Вставьте по одной между стопой и резиной. На резину и ленту вместе оставьте 4,5 мм. Последние 6 мм за крайним отверстием не должны загибаться под нагрузкой. Отметьте ось колёс и проверьте продвижение после полного оборота кривошипа. Первый шаг может быть назад.

Выключите питание. Ролики вверх, кривошипы параллельны длинным красным ручкам. Смотрите на тележку. Правый кривошип направлен назад, левый вперёд. Поверните A рукой на ±87°. В каждом положении проверните D на оборот. Нижний диск трётся, колёса не поднимаются. Верните в показанное положение. Освободите метр пути. Канал 1 на высоте головы, в 60 см впереди.

Файлы модели → follow.py → Открыть код — только для симуляции. Проверка между движениями. Для запуска установите на компьютере Python, ev3-libs и ev3-models по README. Выполните команду выше в папке моделей. Перенесите Porter.rbf через LEGO EV3 Memory Browser.

Запустите Porter. При оранжевом свете удерживайте среднюю кнопку полсекунды и отпустите в течение 4 с. Если держите её, просто отпустите. При зелёном свете уберите руку за 1 с. При сбое нажмите «Назад». EV3 проверяет сигнал во время шага. Пропуск показания останавливает робота. Очень короткое мигание может остаться незамеченным. Отметьте ось. Если после отключения маяка она прошла больше 7 см, прекратите опыт. Перед сбросом выключите питание.

## DE

- 6 und 16 · Zähle die neun Stangenlöcher vom Ende am grauen Kurbelstift. Nutze Loch 2. Loch 1 steht über die Kurbel hinaus.
- 7 und 17 · Nutze Schienenloch 4 von hinten direkt nach den zwei Haltestiften. Noppe außen, Buchse innen. Schiebe das lange Ende des beigen Stifts durch das sechste Oberschenkelloch von oben nach außen. Stecke das kurze Ende in Stangenloch 7. Der Bund bleibt zwischen Stange und Oberschenkel. In Loch 5 zeigt das blaue Kreuz nach außen.
- 8 und 18 · Verbinde Loch 6 des zweiten Oberschenkels mit Stangenloch 9. Sichere die Achse innen mit einer Buchse. Drücke nach dem L-Balken das kurze Gelenk von außen auf, Kreuz auf Blau und Rundloch auf Beige. Baue die andere Seite spiegelbildlich, Kurbeln entgegengesetzt.

Folge für den Sender den Schritten 1–45 und dann 50–52. Lass die Schale weg. Setze beide 5L-Achsen und die roten Buchsen ein. Das obere Loch ist Loch 1. Stecke schwarze Stifte in Loch 3 beider Oberschenkelbalken. Schiebe den äußeren L-Balken mit Loch 2 und 4 ab dem Kreuzende auf. Die Stange dreht sich separat. Setze den Kopf zwischen die Stützen, verstrebe beide Seiten und sichere die Achse mit zwei Buchsen.

Nutze für die Sendersteuerung **Build notes**. Darauf beziehen sich die Nummern. Das Original endet mit Fernsteuerung. Einige Stützen und Verbindungen wurden aus den Bildern erschlossen. Das vollständige Modell hat 234 feste Teile und drei Kabel. Ergänze das Home-Set um zwei 12L-Achsen, eine 4L-Achse und drei Buchsen. Schalte den EV3 aus. Setze die schwarzen Oberschenkelstifte ins dritte Loch von oben. Versetze die Kurbeln um eine halbe Umdrehung. Stütze den Kopf auf der 7L-Achse. Drücke jeden roten Griff seitlich auf beide Stiftpaare.

Setze in Schritt 30 den geladenen Akku oder sechs AA-Zellen ein. Baue den Abstandhalter nach 34. Ist die Schale schon angebaut, stütze die leere Schale, halte die Buchsen und ziehe jede 5L-Achse nur ein Loch (8 mm) heraus. Hebe die Schale mit 22 Teilen ab. Schiebe beide Achsen wieder durch die Buchsen an ihren Platz. Prüfe beide Streben und Buchsen auf festen Sitz. Halte Kabel von den 8 mm langen inneren Enden fern. Es bleiben 212 feste Teile und drei Kabel. Lass den EV3 mit zugänglicher Mittel- und Zurücktaste auf dem Wagen.

Lade am Wagen unter 1–4. Schalte zum Wechseln der AA-Zellen aus. Stütze beide Teile. Ziehe A am Motor ab. Ziehe Räder und Motor zusammen gerade nach unten von den vier blauen Stiften. Nimm den 7L-Balken ab. Wechsle die Zellen und baue alles in umgekehrter Reihenfolge ein.

Führe A (25 cm, mittel) innen am Holm nach unten in die nach hinten gerichtete Buchse unter dem EV3. Meide die Räder. Lege D (35 cm, groß) und 4 (50 cm, IR) außen an je einem Griff entlang. Befestige lose Längen an festen Schienen mit Schlaufen an den Gelenken, fern der Füße. Drehe die Kurbel an beiden Lenkausschlägen von Hand ganz herum. Montiere die Polster und folge den Projekten. Bei Haken, Rutschen oder abhebendem großem Rad sofort stoppen. Richte die Rastnase auf den Schlitz aus. Befestige die Kabel mit weichen Bändern an den festen Streben. Halte Tasten, Display, USB und Ladebuchse frei. Lege die Schlaufe A und beide Bänder innen an den Holm.

Jede Sohle ist mit Platte, Gummi und Klebeband insgesamt 6 mm dick. Klebe außen mittig über den Stift jeder kleinen Nabe eine weiche Schaumstoffscheibe (Ø 12 mm, 4 mm dick). Klebe unter beide schwarzen Balken jedes Fußes eine feste Gummisohle. Breite 22 mm, Länge 20 mm, mit Platte und ablösbarem Klebeband 6 mm dick. Beginne 10 mm vor der Mitte des hinteren blauen Stifts. Die Zehen zeigen zum Wagen. Prüfe den Halt.

Bitte einen Erwachsenen um zwei steife Kunststoffplatten von 22 × 20 × 1,5 mm mit glatten Kanten. Lege je eine zwischen Fuß und Gummi. Nimm für Gummi und Klebeband zusammen 4,5 mm. Die 6 mm vor dem letzten Loch müssen unter Last flach bleiben. Markiere die Radachse und prüfe den Fortschritt nach einer vollen Kurbelumdrehung. Der erste Schritt kann rückwärts gehen.

Strom aus. Rollen oben, Kurbeln parallel zu den langen roten Griffen. Blick zum Wagen. Rechte Kurbel nach hinten, linke nach vorn. Prüfe A von Hand bei ±87°. Drehe D auf jeder Seite einmal herum. Die untere Scheibe muss reiben, ohne dass ein Rad abhebt. Stelle alles wie gezeigt zurück. Halte einen Meter frei. Kanal 1 auf Kopfhöhe, 60 cm voraus.

Modelldateien → follow.py → Code öffnen nur zum Simulieren. Es prüft zwischen den Bewegungen. Installiere zum Fahren Python, ev3-libs und ev3-models am Computer nach README. Führe den Befehl oben im Modellordner aus. Übertrage Porter.rbf mit dem LEGO EV3 Memory Browser.

Starte Porter. Bei Orange halte die Mitteltaste eine halbe Sekunde und lasse sie binnen 4 s los. Hältst du sie schon, lasse sie los. Bei Grün nimm die Hand binnen 1 s weg. Bei Fehler Zurück drücken. Der EV3 prüft während jedes Schritts. Ein fehlender Messwert stoppt die Fahrt. Ein kürzerer Aussetzer kann unbemerkt bleiben. Markiere die Achse. Brich ab, wenn sie nach Abschalten der Bake mehr als 7 cm fährt. Vor dem Zurücksetzen ausschalten.
