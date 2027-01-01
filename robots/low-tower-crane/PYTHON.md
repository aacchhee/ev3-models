# Low Tower Crane

**Simulate only. For hand trials switch off and unplug A and D.** An adult supports the boom and sets up the stand. Keep hands out from under the arm. Face the screen. D on the right raises the front with negative turns. A opens the red gate with positive turns. No extra LEGO is required. The paper load and the test fixture are separate.

![73 · Handle, starting angle, one-way prop and wedge lift](lift.svg)

## Before loading

1. Secure a level 5 mm board under both feet. Support their full length. End the board 63 mm ahead of D. Use its top as zero for the crane, stand and backup. Measure only wedge heights from the bench below. Fit both counterweights. Check both wheel bushes touch the hubs. Leave 4 mm of axle showing. Keep 20 cm clear on all sides. Check USB, charge port, keys and display before positioning the stand.
2. Clamp a **one-way roller support** to the bench. Position its centre 130 mm forward of the D axis and 56 mm towards the middle from the jaw centreline. Keep its width under 26 mm. Use a roller across the boom under the white A housing. It must not touch the moving red parts. Start level with the roller top at 112 mm above the board. Shim to the actual level case.
3. Use a guided rack with a positive pawl, at most 0.5 mm pitch, 0.20 mm play and 0.15 mm flex, and free upward travel to 170 mm. A light take-up spring just follows the housing. Require 0–0.05 N net upward force over the whole stroke. A lab stand with a one-way slide meeting these limits works too. Mark a line across the slider and frame. Test **off the crane** with 210 g over the whole stroke. Require at most 1 mm settlement including play, with no further drift for a minute. Reject a friction lock, a jam or an untested support.
4. Follow the yellow triangle as an angle gauge. Lay the point at the A axle, align one edge with the gate at its closed stop and mark the other edge on a card. Open by 60° to that mark. Keep within 1°. The triangle is 60° at the bottom left independent of print scale. Use a level on the arm. The program takes these two positions as zero. It does not seek either mechanical stop.
5. An adult makes the clear removable keeper at the bottom of figure 73. See [dimensions](../../cad/machines/geometry/models/fll-576/keeper.scad). Use 2 mm polycarbonate with rounded edges, 30 × 40 mm. Limit the whole fixture to 6 g including nylon pins and tape. View the outer bush opposite A with the mouth to the left. Put the centre of the 10 mm opening 16 mm from the left edge and 20 mm up. Fasten the two 4.5 × 10 mm locator pegs flush to the plate at 8 and 16 mm above this axis. Use 1 mm spacers. Seat them 7 mm into the white bracket. Retain the plate with tape around the fixed white part only. Check the axle and exposed bush turn freely.
6. At the empty stop mark the second round hole down the red side through the plate. Repeat at 60° open. Its centre runs on a 16 mm radius. Take the plate away to drill two 4.6 mm holes. Deburr and refit. Never drill or glue a brick. Insert a smooth 4.5 mm pin with a head through either hole, 17 mm from the outer face including 6 mm into the red arm. Tape the head to the plate. Mark a line at the tip. Reject any rubbing, pin creep or more than 1.5° movement, about 0.4 mm at the hole. Test both positions with the arm supported and an empty gate, then over a padded rest with a paper handle. Never force a pin or run a motor with it in place. Pin open before loading.
7. Try the range by hand with the arm continuously supported. The roller must follow up to 23° and prevent any fall throughout. Do not force the arm down. Keep the 35 cm A lead loose outside the roller. Check the 25 cm D cable and release tabs. At 71 and 72 hold the EV3 plugs 22 mm out from their seated positions. Secure the free plugs to the fixed frame, clear of the arm and sockets. Release the pawl only after taking the weight of the unloaded arm. Lower it gently back to level.

## Lift and land

Fold an empty cup 30 mm tall and wide with a flat base. Tape a paper bridle across opposite sides. Give it a flexible 3 mm wide neck with at least 80 mm free to bend. Fold a stiff paper bar 18 mm across, 5 mm front to back and 5 mm high. Tape the neck underneath, centred both ways. Fold a 4 mm wide tab up 6 mm from the top centre of the bar. Keep it parallel to the long edge and no thicker than 0.3 mm. Centre it within 0.5 mm. Include it in the weight limit and hold it during the separate handle test. Check the green beam stands upright and the grey tips are clear. Stretch out the neck. The distance from the base to the bottom of the bar should be 114 mm. Use a ruler and keep within 0.25 mm. Check 2.5 to 3 mm of actual slack at level. With the tray raised 7 mm the neck has room to bend at entry. Take the shortest 80 mm free neck. With 0.25 mm lost to length error, the rim attachment can be as high as needed for this neck or as low as 33.75 mm above the base. At 116.25 mm bar centre height, the underside is 113.75 mm high. With 6.5 mm of tray rise the vertical reach is at most 73.5 mm. Even with 25.9 mm horizontal offset the diagonal needs less than 78 mm. Stop if the neck catches or pulls the cup. Keep the assembly below 4 g. Check the bar and tape separately over the bench with a 12 g test load for one minute. Never put the test weight on the crane.

Before loading, set a guided level 60 × 60 mm tray below the jaws with its centre 97.5 mm ahead of D. Put the 25 cm handle on the side away from the stand. The wedge must raise the top straight up from 5 to 65 mm above the bench and lock at any height. Keep the whole mechanism clear of the feet and stand. Check the empty stroke. Start flush with the board. Pin the gate open. Raise the tray 7 mm and lock. Stand the cup flat with the base centred on the jaw line 94.1 mm ahead of D. Keep within 3 mm. Leave the cup still. With both motor leads out, rehearse gripping and releasing the empty handle. Use long fine tweezers through the middle of the 8 mm slot, perpendicular to the shelves. Pinch the tab front to back. Keep the tool within 4 mm across and 3 mm front to back throughout the slot. Never force a tip behind the bar at the green stop. With the helper ready, raise the bar through the open mouth, its centre 116 mm ahead of D. At a centre height of 116 mm slide the bar towards the tower until its centre is 96 mm ahead of D. Stop if the paper tightens or the cup tips. Lower the bar onto both grey shelves. Slide it gently back the last 1.9 mm until it touches the green stop. Lower the tray to board level, lock it and check for 2.5–3 mm of slack. Keep the neck centred in the slot. Stop if the bar shifts. Make both witness marks only after seating the bar. Check both ends bear equally. Discard a bent bar. With the gate closed the neck must stay behind the moving red crosspiece.

## Computer simulation

Check A and D are distinct. With ev3libs installed, run `python cad/machines/geometry/models/fll-576/trial.py` in the ev3-models folder. The standard simulator has no mechanical stop and will stop red. The supplied stand simulation adds the stop and operates the buttons. Expect two landed results and twelve stops. The two files operate in this sequence.

For [cup.py](cup.py) tap Centre. For [load.py](load.py) tap Up. Release each key. The gate closes in short steps and must stop 57–63° from the gauge. **Check that both ends still rest on the shelves.** The encoder cannot see the cup. In the simulation Right represents checking the gate and stand and fitting the closed pin before lifting. For the unpowered trial, pull the open pin, close by hand, pin closed and check that both ends still rest on the shelves. Hold Left to cancel. Red means keep supporting the arm and check the mechanism.

The first lift aims for 15°, the second for 10°. Watch the cup rise clear, then remain up without help. Mark both slide and cup height on fixed scales before the catch takes the load. Require no more than 1 mm drop at either mark and no further movement for a minute. Stop if the pin takes load. Keep a second rest just below the slide. The simulated pause checks both shafts. On “On tray?” use the handle to lift the same level tray. Keep clear. Raise it until the whole base rests flat and the neck hangs 6–8 mm slack. Lock the wedge. Check the slide mark and measure the slack again. In simulation only, tap Down after that check. An indicated 61–68° stroke opens the gate. The simulation stops for a stall or reverse reading during opening. During the final one second it rejects a rebound outside 61–68°. A smaller rebound can pass. Check the opening by hand before removal. Do not rely on the elapsed time or a fixed box height. A missing confirmation leaves the gate closed. Allow 25 seconds per early prompt and 40 seconds to land.

## Unpowered recovery

Check the cup stays upright. Keep supporting the arm. Keep both leads out. Check the slide mark and the 6–8 mm slack again. Only then pull the pin and open by hand. Pin the gate at 60°.

Lift the tray another 12 mm and lock it. Check 18–20 mm of slack and a flat base. Stop if the gate shifts. Grip the tab again from above. Lift the bar 2 mm off both shelves. Slide it 20 mm parallel to them towards the mouth. Lower it between the tips. Stop if the neck tightens or the cup moves. Measure slack by the extra rise of the tray after first contact. At 23° the lift and slide use less than 10 mm of height. Even with 22 mm sideways offset and only 80 mm of flexible neck the extra reach needed stays below 14 mm. Take the cup away. Support the arm before resetting the catch. On a fault, support the cup and arm first. Check slack, gate and catch before resetting by hand.

## Bounds and comparison

The paired shelves leave 8 mm in the middle. With an 18 mm bar and 2 mm combined centring and side play, 3 mm remains on each shelf. The neck allows 2.5 mm each way. The foot plane is 0.4 mm above the model zero. The pivot is 147.6 mm above the board. At level the shelves are 111.2 mm high. The 114 mm handle leaves 2.8 mm of slack. At 8–23° the predicted rise is 10.6–36.9 mm. A bar seated 94.1 mm ahead of D lifts by 94.1 sin θ + 36.4 (1 − cos θ) before the slack is taken up. Set the roller by first contact. Its ideal centreline contact height is 147.6 + 130 tan θ − 36 / cos θ in mm. Reject more than 3 mm slack, a moving bar or a lift of 10 mm or less. The operator checks both suspension and landing. A loose handle or an empty stroke fails. At the highest trial angle the tray needs at most 5 + 36.9 + 20 = 61.9 mm above the bench. With the base centred 94–101 mm forward, 3 mm of placement error still leaves at least 8.5 mm to the tray edge. Check for swing before contact.

At level the arm requires about 20.7 N mm nose-up. The follower alone supplies at most 6.8 N mm. A 2 N catch at a conservative 122 mm carries 244 N mm against about 44.5 N mm including the cup, up to 8.9 N mm for the keeper and 10 N mm for uncertainty. Test the contact before relying on it. The 37 mm calculated static tipping margin still leaves at least 14 mm with up to 3 mm lost to the keeper after allowing 20 mm for mass distribution, play and motion. We have no measured motor torque or rubber friction for this build.

For [balance.py](balance.py), remove the cup and the test stand. Hold the arm level with a helper. Compare the effort with both wheels and then with one. Left means heavy, Right means light. Release the first key before the second choice. Removing the wheel makes the front heavier. Replace it and the bush immediately. This comparison never runs the motors.

## Setup in four languages

### English

Hand trial only. Power off. Unplug both motors. Fit both wheels. Keep out of the arc. Get an adult to help. Secure a flat 5 mm board under both whole feet. End it 63 mm ahead of D. Measure all crane and stand heights from the board top.

Clamp a roller stand 130 mm ahead of D, 56 mm inwards from the jaw centre. Width under 26 mm. At level the roller touches A at 112 mm.

Use a 0.5 mm ratchet. Allow 0.20 mm play and 0.15 mm flex. Test 112–170 mm away from the crane. A spring scale must read 0–0.05 N upwards.

Test just the stand with 210 g at all heights for a minute. Reject more than 1 mm settlement or any creep. Never put this mass on the crane.

An adult makes the clear 30 × 40 × 2 mm plate shown at 73. Total at most 6 g. Fit the 10 mm hole over the outer bush opposite A. Never drill a brick.

Use two smooth pegs 4.5 × 10 mm. Fit them in the white holes 8 and 16 mm above the axle. Allow 1 mm behind the plate. Tape only to the white part.

Mark the second round hole on the red arm through the clear plate at the empty stop and again 60° open. Drill the loose plate only. Two 4.6 mm holes.

Fit one smooth 4.5 mm pin with a head. Insert 17 mm from the outer face. Try both locks empty. Reject over 1.5° play or any rub. Pin open to load.

With the gate pinned open check up to 23° lift by hand. Support the arm before resetting the catch. Set a level 60 × 60 mm tray on the bench under the jaws. Centre it 97.5 mm ahead of D. Point its 25 cm handle away from the stand. Check the wedge moves straight up from 5 to 65 mm above the bench. Start flush with the board.

Make a 30 mm paper cup under 4 g with a stiff 18 × 5 × 5 mm bar. Centre the 3 mm neck underneath. Base to bar underside 114 mm. Test just the handle at 12 g for a minute. Keep at least 80 mm of the neck flexible. Fold up a centred tab on the bar. Width 4 mm, height 6 mm, thickness at most 0.3 mm. Hold this tab for the load test.

Pin open. Raise the tray 7 mm and lock it. Keep the cup still, centred 94 mm ahead of D. Pinch the tab front to back from above. Use long tweezers with tips within 4 × 3 mm. Lift only the bar at 116 mm ahead of D. Set its centre 116 mm above the board. Slide back to 96 mm. Lower both ends onto the shelves. Slide to green. Lower the tray flush and lock it. Centre the neck. Check both ends and 2.5–3 mm slack before marking. Stop for a snag or tilt.

Pull the pin and close gently by hand. Compare with the empty stop. Stop for a pinch or any difference. Check both ends still rest flat. Pin closed and secure the head through the lift.

Raise by hand. Mark slide and cup heights on fixed scales. Keep a backup rest just below. Let the catch take the weight. At most 1 mm drop at each mark. Stop for creep or pin load. Hold for one minute. Reject any further drop.

Raise the same tray straight up. Keep it level. Lock with the cup flat and 6–8 mm slack. Measure the rise from first contact with the cup base.

Keep both leads out. Check the slide mark and the 6–8 mm slack again. Only then pull the pin and open by hand. Pin the gate at 60°.

Lift the tray another 12 mm and lock it. Check 18–20 mm of slack and a flat base. Stop if the gate shifts.

Grip the tab again from above. Lift the bar 2 mm off both shelves. Slide it 20 mm parallel to them towards the mouth. Lower it between the tips. Stop if the neck tightens or the cup moves.

Support cup and arm if anything slips. Open only on the tray. Remove the bar by the tab and take the cup away before lowering the supported arm by hand.

Simulation only. Check A and D are different. Open code shows the program. Run the following command in the models folder with ev3libs installed. It adds the gate stop and presses the keys.

python cad/machines/geometry/models/fll-576/trial.py

Expect two landings and twelve fault stops. At key the helper skips Down. The gate must stay shut.

### Norsk bokmål

Bare håndprøve. Slå av, koble fra begge motorer og sett på begge hjul. Hold avstand og be en voksen hjelpe. Fest en plan plate på 5 mm under begge føttene. Støtt hele lengden. Forkanten skal være 63 mm foran D. Mål høydene for kran og stativ fra oversiden.

Fest rullestøtten 130 mm foran D og 56 mm innover fra midten av kjeven. Bredde under 26 mm. Rullen berører A ved 112 mm med vannrett arm.

Bruk sperre med 0,5 mm trinn. Maks 0,20 mm slark og 0,15 mm bøy. Prøv 112–170 mm uten kran. Fjærvekten skal vise 0–0,05 N oppover.

Test kun stativet med 210 g i alle høyder i ett minutt. Stopp ved mer enn 1 mm fall eller videre sig. Aldri bruk denne vekten på kranen.

En voksen lager den klare platen på 30 × 40 × 2 mm vist i 73. Maks 6 g i alt. Sett hullet på 10 mm over ytterhylsen motsatt A. Bor aldri i en kloss.

Bruk to glatte stifter 4,5 × 10 mm. Sett dem i de hvite hullene 8 og 16 mm over akselen. La det være 1 mm bak platen. Teip bare på den hvite delen.

Merk det andre runde hullet på den røde armen gjennom platen ved tomt stopp og ved 60° åpning. Bor to hull på 4,6 mm kun i den løse platen.

Bruk én glatt stift på 4,5 mm med hode. Før den 17 mm inn fra utsiden. Test begge låser uten last. Stopp ved gnissing eller over 1,5° slark. Lås åpen før lasting.

Med porten låst åpen prøver du opptil 23° løft for hånd. Støtt armen før du løser ut sperren. Sett et vannrett brett på 60 × 60 mm på benken under kjevene. Midten skal være 97,5 mm foran D. Vend håndtaket på 25 cm bort fra stativet. Sjekk at kilen løfter rett opp fra 5 til 65 mm over benken. Start i flukt med platen.

Lag en 30 mm papirkopp under 4 g med fast tverrstykke 18 × 5 × 5 mm. Fest en 3 mm bred hals midt under. Fra bunn til undersiden er det 114 mm. Test hanken alene med 12 g i ett minutt. Minst 80 mm av halsen må være bøyelig. Brett opp en flik midt på stangen. Bredde 4 mm, høyde 6 mm, tykkelse høyst 0,3 mm. Hold i fliken når du tester vekten.

Lås åpen. Hev brettet 7 mm og lås det. La koppen stå i ro med midten 94 mm foran D. Grip fliken ovenfra, forfra og bakfra. Bruk lang pinsett med spisser innenfor 4 × 3 mm. Løft bare stangen 116 mm foran D. Sett midten 116 mm over platen. Skyv tilbake til 96 mm. Legg begge ender på hyllene. Skyv til grønt. Senk brettet i flukt med platen og lås. Sentrer remsen. Sjekk begge ender og 2,5–3 mm slakk før merking. Stopp hvis noe hekter seg eller vipper.

Trekk ut stiften og lukk forsiktig for hånd. Sammenlign med tomt stopp. Stopp ved klem eller forskjell. Begge ender må ligge flatt. Lås lukket og sikre stifthodet under hele løftet.

Løft for hånd. Merk høyden på sleiden og koppen på faste skalaer. Ha en ekstra støtte like under. La sperren ta vekten. Maks 1 mm fall ved hvert merke. Stopp ved sig eller trykk på stiften. Vent ett minutt. Stopp ved videre fall.

Hev det samme brettet rett opp. Hold det vannrett. Lås med koppen flatt på brettet og 6–8 mm slakk. Mål løftet fra første berøring av bunnen.

La begge kablene være ute. Sjekk merket på sleiden og 6–8 mm slakk igjen. Trekk først da ut stiften og åpne for hånd. Lås ved 60°.

Hev brettet 12 mm til og lås det. Sjekk 18–20 mm slakk og flat bunn. Stopp hvis porten flytter seg.

Grip fliken ovenfra igjen. Løft stangen 2 mm fra begge hyllene. Skyv den 20 mm langs hyllene mot åpningen. Senk den mellom spissene. Stopp hvis remsen strammes eller koppen flytter seg.

Støtt kopp og arm hvis noe glipper. Åpne bare på brettet. Fjern hanken i fliken og ta bort koppen før du senker den støttede armen for hånd.

Bare simulering. A og D må være ulike. Åpne kode viser programmet. Kjør kommandoen i modellmappen med ev3libs installert. Den legger til stopp og trykker på knappene.

python cad/machines/geometry/models/fll-576/trial.py

Vent to landinger og tolv feilstopp. Ved key hopper hjelperen over Ned. Porten må forbli lukket.

### Русский

Ручная проверка. Выключи питание и отключи оба мотора. Поставь оба колеса. Не стой под стрелой. Позови взрослого. Закрепите ровную плиту толщиной 5 мм под обеими опорами по всей длине. Передний край в 63 мм перед D. Отсчитывайте высоты крана и стойки от верха плиты.

Закрепи стойку на 130 мм впереди D и 56 мм к центру от середины захвата. Ширина до 26 мм. При горизонтальной стреле ролик касается A на высоте 112 мм.

Шаг защёлки 0,5 мм. Люфт до 0,20 мм, прогиб до 0,15 мм. Проверьте ход 112–170 мм отдельно от крана. Усилие вверх по динамометру 0–0,05 Н.

Испытай только стойку грузом 210 г по минуте на всех высотах. Допуск 1 мм без дальнейшего сползания. На кран этот груз не ставь.

Взрослый делает прозрачную пластину 30 × 40 × 2 мм по рисунку 73. Всего до 6 г. Наденьте отверстие 10 мм на наружную втулку напротив A. Не сверлите детали конструктора.

Вставьте два гладких штифта 4,5 × 10 мм в белые отверстия на 8 и 16 мм выше оси. За пластиной зазор 1 мм. Крепите лентой только к белой детали.

Через пластину отметьте второе круглое отверстие красного рычага у упора без груза и при открытии на 60°. Снимите пластину и просверлите только в ней два отверстия 4,6 мм.

Вставьте гладкий штифт 4,5 мм с головкой на 17 мм от наружной поверхности. Проверьте оба положения без груза. Стоп при трении или люфте больше 1,5°. Для загрузки зафиксируйте открытым.

Зафиксируйте створку открытой. Вручную проверьте подъём до 23°. Поддержите стрелу перед сбросом защёлки. Поставьте на стол под захват ровный поднос 60 × 60 мм. Центр в 97,5 мм перед D. Направьте ручку длиной 25 см от стойки. Проверьте, что клин поднимает поднос строго вертикально от 5 до 65 мм над столом. Начните вровень с плитой.

Сделай бумажный стаканчик 30 мм легче 4 г с жёсткой планкой 18 × 5 × 5 мм. Подклей шейку шириной 3 мм по центру снизу. От дна до низа планки 114 мм. Отдельно испытай ручку грузом 12 г минуту. Оставь не меньше 80 мм гибкой ленты. Сверху по центру перекладины отогните язычок шириной 4 мм, высотой 6 мм и толщиной до 0,3 мм. При испытании грузом держите за язычок.

Зафиксируйте открытый захват. Поднимите поднос на 7 мм и закрепите. Стаканчик стоит на месте, центр в 94 мм перед D. Длинным пинцетом зажмите язычок сверху, спереди и сзади. Концы вместе не более 4 × 3 мм. Поднимите только перекладину в 116 мм перед D. Центр на высоте 116 мм над плитой. Сдвиньте назад до 96 мм. Опустите концы на полки. Сдвиньте до зелёного упора. Опустите поднос вровень с плитой и закрепите. Выровняйте полоску. До разметки проверьте оба конца и запас 2,5–3 мм. Остановитесь при зацепе или наклоне.

Выньте штифт и плавно закройте вручную. Сравните с упором без груза. Стоп при защемлении или разнице. Оба конца ровно лежат на полках. Вставьте штифт и закрепите головку на всё время подъёма.

Поднимите вручную. Отметьте высоту ползунка и стакана на неподвижных шкалах. Подставьте страховочную опору чуть ниже. Передайте вес защёлке. Допустимо падение до 1 мм по каждой метке. Стоп при сползании или нагрузке на штифт. Выждите минуту. При дальнейшем опускании остановитесь.

Поднимите тот же поднос строго вверх без наклона. Закрепите, когда дно лежит ровно и запас равен 6–8 мм. Считайте подъём от первого касания дна.

Кабели отключены. Ещё раз проверьте метку ползунка и слабину 6–8 мм. Только тогда выньте штифт и откройте вручную. Зафиксируйте при 60°.

Поднимите поднос ещё на 12 мм и закрепите. Слабина 18–20 мм. Дно ровно лежит. Если створка сдвинется, остановитесь.

Снова возьмитесь пинцетом за язычок сверху. Приподнимите перекладину на 2 мм над полками. Сдвиньте её вдоль них на 20 мм к выходу. Опустите между концами. Остановитесь, если полоска натянулась или стаканчик сдвинулся.

При срыве поддержи стаканчик и стрелу. Открывай только на площадке. Вынь планку за язычок и убери стаканчик. Придерживая стрелу, опусти её вручную.

Только симуляция. Проверь, что A и D различны. «Открыть код» показывает программу. Выполни команду в папке моделей с установленной ev3libs. Она добавляет упор и нажимает кнопки.

python cad/machines/geometry/models/fll-576/trial.py

Ожидайте две посадки и двенадцать остановок при сбоях. В случае key помощник пропускает «Вниз». Створка остаётся закрытой.

### Deutsch

Handprobe. Ausschalten, beide Motoren abstecken und beide Räder aufsetzen. Hebebereich meiden. Erwachsene helfen. Befestige eine ebene 5-mm-Platte unter beiden Füßen. Beide müssen ganz aufliegen. Vorderkante 63 mm vor D. Miss die Höhen von Kran und Ständer ab Plattenoberseite.

Rollenstütze 130 mm vor D und 56 mm von der Greifermitte nach innen festklemmen. Unter 26 mm breit. Bei waagerechtem Arm berührt die Rolle A bei 112 mm.

Sperrklinke mit 0,5 mm Teilung verwenden. Bis 0,20 mm Spiel und 0,15 mm Durchbiegung. Hub 112–170 mm ohne Kran prüfen. Federwaage soll 0–0,05 N aufwärts zeigen.

Nur die Stütze in allen Höhen eine Minute mit 210 g prüfen. Höchstens 1 mm Absinken ohne Nachrutschen. Dieses Gewicht nie an den Kran hängen.

Ein Erwachsener baut die klare Platte aus 73 mit 30 × 40 × 2 mm. Insgesamt höchstens 6 g. Das 10-mm-Loch über die äußere Buchse gegenüber A setzen. Keine Bausteine bohren.

Zwei glatte Stifte 4,5 × 10 mm in die weißen Löcher 8 und 16 mm über der Achse setzen. 1 mm Abstand hinter der Platte lassen. Nur am weißen Teil festkleben.

Das zweite Rundloch am roten Arm durch die Platte markieren, leer am Anschlag und bei 60° Öffnung. Platte abnehmen. Nur in die lose Platte zwei Löcher mit 4,6 mm bohren.

Einen glatten Kopfstift mit 4,5 mm von außen 17 mm einführen. Beide Sperren leer testen. Bei Reibung oder über 1,5° Spiel stoppen. Zum Beladen offen sichern.

Mit offen gesichertem Tor von Hand bis 23° heben. Arm vor dem Lösen der Sperre abstützen. Stelle ein waagerechtes Tablett von 60 × 60 mm unter die Backen auf den Tisch. Mitte 97,5 mm vor D. Richte den 25 cm langen Griff vom Ständer weg. Prüfe den senkrechten Hub mit dem Keil von 5 bis 65 mm über dem Tisch. Starte bündig mit der Platte.

30-mm-Papierbecher unter 4 g mit steifem Steg 18 × 5 × 5 mm falten. 3 mm breiten Hals mittig darunter befestigen. Boden bis Stegunterseite 114 mm. Nur Griff eine Minute mit 12 g prüfen. Mindestens 80 mm des Halses müssen biegsam bleiben. Falte oben in der Mitte des Stegs eine Lasche hoch. Breite 4 mm, Höhe 6 mm, Dicke höchstens 0,3 mm. Halte sie beim Belastungstest fest.

Offen verriegeln. Hebe das Tablett um 7 mm und sichere es. Der Becher bleibt mittig 94 mm vor D stehen. Greife die Lasche von oben, vorn und hinten. Lange Pinzette, Spitzen zusammen höchstens 4 × 3 mm. Hebe nur den Steg 116 mm vor D. Mitte 116 mm über der Platte. Zurück auf 96 mm schieben. Lege beide Enden auf die Ablagen. Schiebe bis Grün. Senke das Tablett bündig ab und sichere es. Zentriere den Streifen. Prüfe beide Enden und 2,5–3 mm Spiel vor dem Markieren. Bei Klemmen oder Kippen stoppen.

Stift ziehen und vorsichtig von Hand schließen. Mit leerem Anschlag vergleichen. Bei Klemmen oder Abweichung stoppen. Beide Enden müssen flach aufliegen. Geschlossen sichern und Stiftkopf vor dem Heben festkleben.

Von Hand anheben. An festen Skalen die Höhe von Schieber und Becher markieren. Zweite Stütze knapp darunter halten. Sperre belasten. Höchstens 1 mm Abfall je Marke. Bei Nachgeben oder Druck auf den Stift stoppen. Eine Minute warten. Bei weiterem Absinken stoppen.

Hebe dasselbe Tablett senkrecht an. Halte es waagerecht. Verriegle es bei flach aufliegendem Becher und 6–8 mm Spiel. Miss den Hub ab der ersten Berührung des Becherbodens.

Beide Kabel bleiben ab. Marke am Schieber und 6–8 mm Spiel erneut prüfen. Erst dann Stift ziehen und von Hand öffnen. Bei 60° sichern.

Tablett weitere 12 mm anheben und sichern. 18–20 mm Spiel und flache Auflage prüfen. Bei Torbewegung stoppen.

Greife die Lasche wieder von oben. Hebe den Steg 2 mm von beiden Ablagen ab. Schiebe ihn 20 mm parallel zu den Ablagen zur Öffnung. Senke ihn zwischen den Spitzen ab. Stopp, wenn der Streifen straff wird oder der Becher sich bewegt.

Bei Rutschen Becher und Arm stützen. Erst auf der Platte öffnen. Steg an der Lasche lösen und Becher entfernen. Abgestützten Arm von Hand senken.

Nur Simulation. A und D müssen verschieden sein. Code öffnen zeigt das Programm. Befehl im Modellordner mit installiertem ev3libs ausführen. Er ergänzt Anschlag und Tastendrücke.

python cad/machines/geometry/models/fll-576/trial.py

Zwei Landungen und zwölf Fehlerstopps erwarten. Bei key wird die Taste Unten ausgelassen. Das Tor muss zu bleiben.
