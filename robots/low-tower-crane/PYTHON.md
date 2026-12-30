# Low Tower Crane

**Simulate only. For hand trials switch off and unplug A and D.** An adult supports the boom and sets up the stand. Keep hands out from under the arm. Face the screen. D on the right raises the front with negative turns. A opens the red gate with positive turns. No extra LEGO is required. The paper load and the test fixture are separate.

![73 · Handle, starting angle, one-way prop and wedge lift](lift.svg)

## Before loading

1. Fit both counterweights. Check both wheel bushes touch the hubs. Leave 4 mm of axle showing. Keep 20 cm clear on all sides. Check USB, charge port, keys and display before positioning the stand.
2. Clamp a **one-way roller support** to the bench. Position its centre 130 mm forward of the D axis and 56 mm towards the middle from the jaw centreline. Keep its width under 26 mm. Use a roller across the boom under the white A housing. It must not touch the moving red parts. Start level with the roller top at 112 mm above the table. Shim to the actual level case.
3. Use a guided rack with a positive pawl, at most 1 mm pitch, and free upward travel to 170 mm. A light take-up spring just follows the housing. Require 0–0.05 N net upward force over the whole stroke. A lab stand with a one-way slide meeting these limits works too. Mark a line across the slider and frame. Test **off the crane** with 210 g over the whole stroke. Require at most 1 mm settlement including play, with no further drift for a minute. Reject a friction lock, a jam or an untested support.
4. Follow the yellow triangle as an angle gauge. Lay the point at the A axle, align one edge with the gate at its closed stop and mark the other edge on a card. Open by 60° to that mark. Keep within 1°. The triangle is 60° at the bottom left independent of print scale. Use a level on the arm. The program takes these two positions as zero. It does not seek either mechanical stop.
5. Try the range by hand with the arm continuously supported. The roller must follow up to 23° and prevent any fall throughout. Do not force the arm down. Keep the 35 cm A lead loose outside the roller. Check the 25 cm D cable and release tabs. Release the pawl only after taking the weight of the unloaded arm. Lower it gently back to level.

## Lift and land

Fold an empty cup 30 mm tall and wide with a flat base. Tape a paper bridle across opposite sides. Give it a flexible 3 mm wide neck with at least 80 mm free to bend. Fold a stiff paper bar 18 mm across, 5 mm front to back and 5 mm high. Tape the neck underneath, centred both ways. Check the green beam stands upright and the grey tips are clear. Stretch out the neck. The distance from the base to the bottom of the bar should be 115 mm. Keep the assembly below 4 g. Check the bar and tape separately over the bench with a 12 g test load for one minute. Never put the test weight on the crane.

Put the cup between the open jaws on the table. With long tongs raise the bar through the open mouth, its centre 116 mm ahead of D. At a centre height of 116 mm slide the bar towards the tower until its centre is 96 mm ahead of D. Lower it onto both grey shelves. Keep the paper in the centre slot. Check both ends bear equally. Discard a bent bar. With the gate closed the neck must stay behind the moving red crosspiece.

## Computer simulation

Check A and D are distinct. With ev3libs installed, run `python cad/machines/geometry/models/fll-576/trial.py` in the ev3-models folder. The standard simulator has no mechanical stop and will stop red. The supplied stand simulation adds the stop and operates the buttons. Expect two landed results and six stops. The two files operate in this sequence.

For [cup.py](cup.py) tap Centre. For [load.py](load.py) tap Up. Release each key. The gate closes in short steps and must stop 57–63° from the gauge. **Check that both ends still rest on the shelves.** The encoder cannot see the cup. Only after checking the gate and stand, tap Right to lift. Hold Left to cancel. Red means keep supporting the arm and check the mechanism.

The first lift aims for 15°, the second for 10°. Watch the cup rise clear, then remain up without help. The program watches both shafts for two seconds. On “On tray?” slide a level 60 × 60 mm platform from the side under the actual cup. Use a remote handle or ruler 25 cm long. Use a guided platform with a sliding wedge underneath so the top can rise from 5 to 65 mm without tilting. Keep the platform clear of the stand. Raise it until the whole base rests flat and the neck hangs 6–8 mm slack. Lock the wedge. Only then tap Down. Do not rely on the elapsed time or a fixed box height. A missing confirmation leaves the gate closed. Allow 25 seconds per early prompt and 40 seconds to land.

## Unpowered recovery

Check the cup stays upright. Keep supporting the arm. When the gate is fully open, unplug both motors. Raise the tray another 12 mm and lock it. Check 18–20 mm of slack. Keep the base flat. Use tongs. Lift the bar 2 mm off both shelves. Slide it 20 mm parallel to them towards the mouth. Lower it between the tips. Stop if the neck tightens or the cup moves. Measure slack by the extra rise of the tray after first contact. At 23° the lift and slide use less than 10 mm of height. Even with 22 mm sideways offset and only 80 mm of flexible neck the extra reach needed stays below 14 mm. Take the cup away. Support the arm before resetting the catch. On a fault, support the cup and arm first. Check slack, gate and catch before resetting by hand.

## Bounds and comparison

The paired shelves leave 8 mm in the middle. With an 18 mm bar and 2 mm combined centring and side play, 3 mm remains on each shelf. The neck allows 2.5 mm each way. At 8–23° the predicted lift after taking up 3 mm slack is 11–39 mm. The operator checks both suspension and landing. A loose handle or an empty stroke fails.

At level the arm requires about 20.7 N mm nose-up. The follower alone supplies at most 6.8 N mm. A 2 N catch at a conservative 122 mm carries 244 N mm against about 35.5 N mm including the cup and 10 N mm for uncertainty. Test the contact before relying on it. The 37 mm calculated static tipping margin still leaves 17 mm after allowing 20 mm for mass distribution, play and motion. We have no measured motor torque or rubber friction for this build.

For [balance.py](balance.py), remove the cup and the test stand. Hold the arm level with a helper. Compare the effort with both wheels and then with one. Left means heavy, Right means light. Release the first key before the second choice. Removing the wheel makes the front heavier. Replace it and the bush immediately. This comparison never runs the motors.

## Setup in four languages

### English

Hand trial only. Power off. Unplug both motors. Fit both wheels. Keep out of the arc. Get an adult to help.

Clamp a roller stand 130 mm ahead of D, 56 mm inwards from the jaw centre. Width under 26 mm. At level the roller touches A at 112 mm.

Use a pawl with 1 mm pitch or less. Test 112–170 mm travel away from the crane. A spring scale must show 0–0.05 N upward force.

Test just the stand with 210 g at all heights for a minute. Reject more than 1 mm settlement or any creep. Never put this mass on the crane.

Open the gate 60° from the empty stop. Check by hand up to 23° lift. Support the arm before resetting the pawl.

Make a 30 mm paper cup under 4 g with a stiff 18 × 5 × 5 mm bar. Centre the 3 mm neck underneath. Base to bar underside 115 mm. Test just the handle at 12 g for a minute. Keep at least 80 mm of the neck flexible.

Use long tongs. Raise the bar centre to 116 mm high and 116 mm ahead of D. Slide back to 96 mm and rest on both shelves. Compare empty and loaded stops. Reject a pinch or any difference.

Raise the arm by hand. Slide a 60 × 60 mm tray in from the side with a 25 cm handle. Lift it level on a wedge from 5 to 65 mm until the base rests flat with 6–8 mm slack. Lock the wedge.

When the gate is fully open, unplug both motors. Raise the tray another 12 mm and lock it. Check 18–20 mm of slack. Keep the base flat.

Use tongs. Lift the bar 2 mm off both shelves. Slide it 20 mm parallel to them towards the mouth. Lower it between the tips. Stop if the neck tightens or the cup moves.

Support cup and arm if anything slips. Open only on the tray. Remove the bar with tongs and take the cup away before lowering the supported arm by hand.

Simulation only. Check A and D are different. Open code shows the program. Run the following command in the models folder with ev3libs installed. It adds the gate stop and presses the keys.

python cad/machines/geometry/models/fll-576/trial.py

Expect two landings and six fault stops. Without a gate stop the plain simulator stops red too.

### Norsk bokmål

Bare håndprøve. Slå av, koble fra begge motorer og sett på begge hjul. Hold avstand og be en voksen hjelpe.

Fest rullestøtten 130 mm foran D og 56 mm innover fra midten av kjeven. Bredde under 26 mm. Rullen berører A ved 112 mm med vannrett arm.

Bruk sperre med trinn på høyst 1 mm. Test 112–170 mm uten kranen. En fjærvekt skal vise 0–0,05 N oppover.

Test kun stativet med 210 g i alle høyder i ett minutt. Stopp ved mer enn 1 mm fall eller videre sig. Aldri bruk denne vekten på kranen.

Åpne porten 60° fra tomt stopp. Sjekk opptil 23° løft for hånd. Støtt armen før du løser ut sperren.

Lag en 30 mm papirkopp under 4 g med fast tverrstykke 18 × 5 × 5 mm. Fest en 3 mm bred hals midt under. Fra bunn til undersiden er det 115 mm. Test hanken alene med 12 g i ett minutt. Minst 80 mm av halsen må være bøyelig.

Bruk lang tang. Løft midten til 116 mm høyde og 116 mm foran D. Skyv tilbake til 96 mm og legg på begge hyllene. Sammenlign stopp med og uten last. Stopp ved klem eller ulik stilling.

Løft armen for hånd. Skyv et brett 60 × 60 mm inn fra siden med 25 cm håndtak. Hev vannrett med kile fra 5 til 65 mm til bunnen står flatt med 6–8 mm slakk. Lås kilen.

Når porten er helt åpen, koble fra begge motorer. Hev brettet 12 mm til og lås det. Sjekk 18–20 mm slakk. Hele bunnen skal stå flatt.

Bruk tang. Løft tverrstykket 2 mm fra begge hyller. Skyv det 20 mm parallelt med dem mot åpningen. Senk mellom spissene. Stopp hvis halsen strammes eller koppen flytter seg.

Støtt kopp og arm hvis noe glipper. Åpne bare på brettet. Fjern hanken med tang og ta bort koppen før du senker den støttede armen for hånd.

Bare simulering. A og D må være ulike. Åpne kode viser programmet. Kjør kommandoen i modellmappen med ev3libs installert. Den legger til stopp og trykker på knappene.

python cad/machines/geometry/models/fll-576/trial.py

Vent to landinger og seks feilstopp. Uten stopp for porten viser enkel simulator også rødt.

### Русский

Ручная проверка. Выключи питание и отключи оба мотора. Поставь оба колеса. Не стой под стрелой. Позови взрослого.

Закрепи стойку на 130 мм впереди D и 56 мм к центру от середины захвата. Ширина до 26 мм. При горизонтальной стреле ролик касается A на высоте 112 мм.

Шаг стопора до 1 мм. Отдельно от крана проверь ход 112–170 мм. Усилие вверх по динамометру 0–0,05 Н.

Испытай только стойку грузом 210 г по минуте на всех высотах. Допуск 1 мм без дальнейшего сползания. На кран этот груз не ставь.

Открой створку на 60° от упора без груза. Вручную проверь подъём до 23°. Поддержи стрелу перед снятием стопора.

Сделай бумажный стаканчик 30 мм легче 4 г с жёсткой планкой 18 × 5 × 5 мм. Подклей шейку шириной 3 мм по центру снизу. От дна до низа планки 115 мм. Отдельно испытай ручку грузом 12 г минуту. Оставь не меньше 80 мм гибкой ленты.

Длинными щипцами подними центр планки на высоту 116 мм в 116 мм перед D. Сдвинь к башне до 96 мм и положи на обе полки. Сравни упор с грузом и без. При зажиме или разнице остановись.

Подними стрелу рукой. Сбоку подведи площадку 60 × 60 мм ручкой 25 см. Подними клином в пределах 5–65 мм без наклона до полной опоры дна с провисом 6–8 мм. Зафиксируй клин.

Полностью открой ворота и отключи оба мотора. Подними площадку ещё на 12 мм и закрепи. Проверь провис 18–20 мм. Всё дно стоит ровно.

Щипцами приподними планку на 2 мм над полками. Сдвинь её на 20 мм параллельно им к выходу. Опусти между концами. Остановись, если подвес натянулся или стаканчик сдвинулся.

При срыве поддержи стаканчик и стрелу. Открывай только на площадке. Вынь планку щипцами и убери стаканчик. Придерживая стрелу, опусти её вручную.

Только симуляция. Проверь, что A и D различны. «Открыть код» показывает программу. Выполни команду в папке моделей с установленной ev3libs. Она добавляет упор и нажимает кнопки.

python cad/machines/geometry/models/fll-576/trial.py

Ожидай две посадки и шесть остановок при сбоях. Обычный симулятор без упора тоже остановится с красным сигналом.

### Deutsch

Handprobe. Ausschalten, beide Motoren abstecken und beide Räder aufsetzen. Hebebereich meiden. Erwachsene helfen.

Rollenstütze 130 mm vor D und 56 mm von der Greifermitte nach innen festklemmen. Unter 26 mm breit. Bei waagerechtem Arm berührt die Rolle A bei 112 mm.

Sperrklinke mit höchstens 1 mm Teilung verwenden. Hub von 112 bis 170 mm getrennt vom Kran prüfen. Federwaage soll 0–0,05 N nach oben zeigen.

Nur die Stütze in allen Höhen eine Minute mit 210 g prüfen. Höchstens 1 mm Absinken ohne Nachrutschen. Dieses Gewicht nie an den Kran hängen.

Klappe vom leeren Anschlag aus 60° öffnen. Bis 23° Hub von Hand prüfen. Vor dem Lösen der Sperre Arm abstützen.

30-mm-Papierbecher unter 4 g mit steifem Steg 18 × 5 × 5 mm falten. 3 mm breiten Hals mittig darunter befestigen. Boden bis Stegunterseite 115 mm. Nur Griff eine Minute mit 12 g prüfen. Mindestens 80 mm des Halses müssen biegsam bleiben.

Mit langer Zange Stegmitte auf 116 mm Höhe und 116 mm vor D heben. Auf 96 mm zurückschieben und auf beide Ablagen legen. Anschlag mit und ohne Last vergleichen. Bei Klemmen oder Unterschied abbrechen.

Arm von Hand heben. Platte 60 × 60 mm mit 25 cm Griff seitlich einschieben. Mit Keil waagerecht zwischen 5 und 65 mm anheben bis der Boden flach steht und der Hals 6–8 mm Spiel hat. Keil sichern.

Bei ganz offenem Tor beide Motoren abstecken. Platte weitere 12 mm anheben und sichern. 18–20 mm Spiel prüfen. Boden flach halten.

Steg mit Zange 2 mm von den Ablagen abheben. 20 mm parallel dazu zur Öffnung schieben. Zwischen den Spitzen absenken. Bei Zug am Hals oder Bewegung des Bechers stoppen.

Bei Rutschen Becher und Arm stützen. Erst auf der Platte öffnen. Steg mit Zange lösen und Becher entfernen. Abgestützten Arm von Hand senken.

Nur Simulation. A und D müssen verschieden sein. Code öffnen zeigt das Programm. Befehl im Modellordner mit installiertem ev3libs ausführen. Er ergänzt Anschlag und Tastendrücke.

python cad/machines/geometry/models/fll-576/trial.py

Zwei Landungen und sechs Fehlerstopps erwarten. Ohne Anschlag stoppt auch der einfache Simulator mit Rot.
