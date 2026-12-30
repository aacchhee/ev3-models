# RobotArm · EV3

[English](#english) · [Norsk bokmål](#norsk-bokmål) · [Русский](#русский) · [Deutsch](#deutsch)

## English

**Adult only.** Use the original LEGO EV3 firmware. If any check fails or the stop is uncertain, keep power off and skip the motor test.

1. Power off. Leave D empty. Trace each cable by hand. The scan checks types and cannot tell the two large motors apart. **A medium gripper · B large lift · C large swivel · 1 touch · 3 colour**. Keep D empty through launch. The empty check brakes and releases A–D even if you skip Enter.
2. Keep the power off for steps 183–185. Set both loads aside. Support motor A by the casing while a helper removes the spacer and stand. Set the links level, the gripper open and the touch sensor just pressed. Let go from the side. If the arm moves on its own, keep power off, put the stand and spacer back and skip the test.
3. Switch on and open **Brick Apps → Port View**. Check that touch sensor 1 is pressed and reflected light on 3 is at least 32%. If either check fails, switch off. Never lift the arm to seek light. Check the ports. Press **Back**, the small button just below the screen on the left. Confirm the menu returns without motion. This checks the button only.

### Send without starting

On a PC with Python 3.10+, Git and USB access to the EV3, open the [repository](../../) folder for these steps. Close other EV3 programs and connect USB. Replace BRICK_ID with the twelve digits and letters in **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb robot-arm BRICK_ID
```

Save any previous `PyRBF/Samples.bin` log before launch. Starting the program can replace it even if a check fails.

Wait for **Verified**. This checks the default wiring and reads the saved program back. On an error, do not start an older copy. Disconnect USB before moving.

### Empty check

Keep everyone outside the swept area and away from gears. Allow for a drop when power releases. Only proceed if Back is safely reachable. Before the empty run, set up a front view along the arm as in step 189, picture 2. Align a millimetre scale with the fingertips outside the sweep. Record the gap and pickup height on video.
Compare the first move of each motor with steps 188 and 189.

- **C** swings the arm 10° away from the EV3, then back to the touch sensor.
- **B** lowers the arm by 6°.
- **A** closes the empty gripper and reopens it. B then lifts the arm back to level.

The program notices a motor that does not turn. It cannot see which way the arm moves. If the arm swings the wrong way or B and C are swapped, the touch sensor should stay pressed and end the test after that first move. No sensor detects a lift that moves the wrong way, so your eyes are the only check. From the open pose the empty gripper closes first whichever way A turns. The light can stay bright several degrees above or below level.

For wrong motion, rubbing or a stall press **Back** immediately. The firmware stops the program. The example does not poll Back. Stay clear until everything settles. Power off before resetting to the illustrated start.

Immediately before Enter, check by eye that the arm is still level with no support. A bright reading can also occur off level. If the arm shifts, switch off, wait for it to settle and put the stand and spacer back. Never steady it while powered. Watch actual motion throughout. “Returned” only means that the touch sensor is pressed and the light reading is high again. It does not prove the directions or a level arm.

Select **File Navigation → PyRBF → RobotArm** and hold **Enter** as it opens. Motion can start immediately. The program reads Enter once. Releasing it does **not** stop the motors.

### FoamMove · separate adult trial

**Complete RobotArm empty first.** Use only the tested build and wiring above. Leave the LEGO loads, rolls and cubes aside. The following is a supervised experiment. The sensors cannot see slip, grip or level. If any check is uncertain, leave the arm off and supported.

1. Use a firm, level, nonslip table. With power off, mark all eight feet. Mark **1** under the centre of the open fingers, 113 mm from the swivel. For **2**, go 49 mm across away from the EV3 and 12 mm back towards the swivel. Mark centre crosses within 1 mm. Clear the entire 26° arc and the space below it. Allow more room than the red area in step 190.
2. Use one dry, soft open-cell foam block **43 mm across the jaws × 46 mm along the arm × 52 mm tall**, each within 0.5 mm, **2–2.5 g**. Weigh it. Mark the centre on top. With power isolated, support the wrist by motor A's casing. Check the empty path with a soft gauge at both marks. Keep hands out of the jaws. Never force a gear.
3. Disconnect power. Centre the block at mark 1 over a soft mat. Support motor A by its casing and gently lower the open fingers around the block to the recorded pickup height (6° down). Stop if you feel resistance. Use a padded tool to close the jaws to the same gap as in the empty check (28–39 mm). The block must stay upright, held at all four tips, without slip for 15 s when lifted 10 mm by the supported wrist. With everyone clear, ease support away for 15 s. Require no movement, then support again and check free release. Any binding, sag when support is withdrawn, rocking or taut cable ends the trial.

Use the same PC setup, with the arm empty. Send the second file without starting it.

```sh
python -m examples.send_checked --usb --foam robot-arm BRICK_ID
```

Wait for **Verified**, disconnect USB and switch off. Before each start, repeat the pose and sensor checks in 184–186. Leave USB disconnected. Check crank pins horizontal, unaided level, touch 1 just pressed and light 3 ≥32%. Keep Back within safe reach.

- Open **File Navigation → PyRBF → FoamMove** holding Enter. At **Enter off. Hold UP**, release Enter and hold ↑ within 3 s. Keep ↑ down to the end. It is checked between moves only. **Back** is the immediate stop.
- Test Back during the first empty turn. After shutdown and reset, run the entire path empty three times. Watch C leave by 10° and rehome, B lower, A close, B lift, C swing 26°, B lower, A open, B lift clear and C return. Verify support, cables and both marks. The arm must stay put after release.
- Only after all checks, power off and use a soft strip to slide the block onto 1 within 1 mm. Remove the strip from the side. Repeat the start checks. Require **three unaided transfers**. Each time the bottom clears the table by ≥10 mm, touches down before release and stays upright within 6 mm of 2. The open gripper returns over 1 within 3 mm, links within 3 mm of level. Check the feet and home readings. Switch off between runs. Move only the block back.

For slip, sag, wrong motion, rubbing, stall, foot movement or any fault, press **Back** immediately. The motors can release on a fault or power loss. Never catch the arm or block. Wait until still, switch off and restore the support. Start over with the empty checks after correcting the cause. **Check block and home** only reports the program reached its last check.

## Norsk bokmål

**Kun voksne.** Bruk original LEGO EV3-fastvare. Ved feil eller usikker stopp skal strømmen være av. Hopp over motortesten.

1. Slå av. La D stå tom. Følg hver kabel for hånd. Skanningen sjekker typer, men skiller ikke de to store motorene. **A mellomstor klo · B stor løft · C stor sving · 1 trykk · 3 farge**. La D stå tom også ved start. Tomtesten bremser og slipper A–D selv uten Enter.
2. Hold strømmen av i trinn 183–185. Legg begge lastene til side. Støtt motor A i motorhuset mens en hjelper fjerner mellomlegget og støtten. Hold stagene vannrette med åpen klo og trykksensoren så vidt trykket inn. Trekk hånden til siden. Hvis armen beveger seg av seg selv, la strømmen være av, sett støtten og mellomlegget tilbake og dropp testen.
3. Slå på og åpne **Brick Apps → Port View**. Sjekk at trykksensor 1 er trykket inn og at 3 viser minst 32 % reflektert lys. Slå av ved avvik. Ikke løft armen for å finne lys. Sjekk portene. Trykk på **Back**, den lille knappen rett under skjermen til venstre. Menyen skal komme tilbake uten bevegelse. Dette tester bare knappen.

### Overføring uten start

Bruk en PC med Python 3.10 eller nyere, Git og USB-tilgang til EV3. Åpne [prosjektmappen](../../). Lukk andre EV3-programmer og koble til USB. Bytt ut BRICK_ID med de tolv tegnene i **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb robot-arm BRICK_ID
```

Lagre den gamle loggen `PyRBF/Samples.bin` før start. Den kan bli overskrevet selv om en kontroll feiler.

Vent på **Verified**. Verktøyet sjekker standardkoblingen og leser tilbake programmet. Ved feil skal du ikke starte en eldre kopi. Koble fra USB før bevegelse.

### Test uten last

Hold alle unna tannhjul og hele bevegelsesområdet. Deler kan falle når motorene slipper. Du må nå Back trygt. Før tomtesten setter du kameraet rett foran kloen langs armen som på bilde 2 i trinn 189. Rett inn en millimeterskala ved fingerspissene utenfor svingområdet. Film åpningen og gripehøyden.
Sammenlign den første bevegelsen til hver motor med trinn 188 og 189.

- **C** svinger armen 10° bort fra EV3 og så tilbake til trykksensoren.
- **B** senker armen 6°.
- **A** lukker og åpner den tomme kloen. Deretter løfter B armen tilbake til vannrett.

Programmet oppdager en motor som står stille. Det ser ikke hvilken vei armen beveger seg. Hvis armen svinger feil vei eller B og C er byttet om, skal trykksensoren forbli trykket inn og testen avsluttes etter den første bevegelsen. Ingen sensor oppdager at løftet går feil vei. Da er det bare du som kan se det. Fra åpen stilling lukker den tomme kloen seg først uansett hvilken vei A dreier. Lyset kan være sterkt også flere grader over eller under vannrett.

Ved feil retning, gnissing eller låsing trykker du **Back** straks. Fastvaren stopper programmet. Eksemplet leser ikke Back. Hold avstand til alt står stille. Slå av før du stiller tilbake til startposisjonen.

Se etter rett før Enter at armen fortsatt er vannrett uten støtte. Lyset kan være sterkt også med skrå arm. Hvis armen forskyver seg, slå av, vent til alt står stille og sett støtten og mellomlegget tilbake. Støtt aldri armen med strømmen på. Følg bevegelsene hele tiden. «Returned» betyr bare at trykksensoren er trykket inn og lysverdien er høy igjen. Det beviser verken riktig retning eller vannrett arm.

Velg **File Navigation → PyRBF → RobotArm** og hold **Enter** inne mens det åpnes. Bevegelsen kan begynne straks. Programmet leser Enter én gang. Å slippe den stopper **ikke** motorene.

### FoamMove · egen test for voksne

**Fullfør først RobotArm uten last.** Bruk bare modellen og koblingen du nettopp testet. Legg LEGO-lastene, rullene og kubene til side. Dette er et forsøk under oppsyn. Sensorene ser verken glipp, grep eller vannrett stilling. Ved tvil skal armen være avslått og støttet.

1. Bruk et fast, vannrett og sklisikkert bord. Slå av og merk alle åtte føttene. Merk **1** under midten av den åpne kloen, 113 mm fra dreieaksen. For **2** måler du 49 mm på tvers bort fra EV3 og 12 mm tilbake mot aksen. Sett kryss med 1 mm nøyaktighet. Rydd hele buen på 26° og rommet under den, også utenfor det røde feltet i trinn 190.
2. Bruk én tørr, myk skumgummikloss med åpne celler, **43 mm mellom kjevene × 46 mm langs armen × 52 mm høy**, avvik høyst 0,5 mm, **2–2,5 g**. Vei den. Merk midten på toppen. Koble fra strømmen og støtt håndleddet ved huset til motor A. Kontroller den tomme banen ved begge merkene med en myk mal. Hold hendene unna kloen. Bruk aldri makt på tannhjulene.
3. Koble fra strømmen. Sentrer klossen på merke 1 over en myk matte. Støtt motor A i huset og senk de åpne fingrene forsiktig rundt klossen til samme høyde (6° ned). Stopp ved motstand. Bruk et polstret verktøy til å lukke kloen til samme åpning som i tomtesten (28–39 mm). Løft 10 mm ved å støtte håndleddet. Alle fire spissene skal holde klossen oppreist uten glidning i 15 s. Hold alle unna og trekk støtten rolig bort i 15 s. Krev at alt står stille, støtt igjen og sjekk at kloen slipper fritt. Avslutt ved motstand, sig uten støtte, vingling eller stram kabel.

Bruk samme PC-oppsett med tom klo. Send den andre filen uten å starte.

```sh
python -m examples.send_checked --usb --foam robot-arm BRICK_ID
```

Vent på **Verified**, trekk ut USB og slå av. Gjenta kontrollene av stilling og sensorer i trinn 184–186 før hver start. La USB være frakoblet. Sjekk vannrette veivtapper, vannrette stag uten støtte, trykksensor 1 så vidt inne og lys på 3 ≥32 %. Du må nå Back trygt.

- Åpne **File Navigation → PyRBF → FoamMove** mens du holder Enter. Ved **Enter off. Hold UP** slipper du Enter og holder ↑ inne innen 3 s. Hold ↑ til slutt. Den sjekkes bare mellom bevegelsene. **Back** stopper straks.
- Test Back under første tomme sving. Slå av, still tilbake og kjør hele banen uten last tre ganger. C svinger 10° og går hjem, B senker, A lukker, B løfter, C svinger 26°, B senker, A åpner, B løfter klar og C går hjem. Sjekk stabilitet, kabler og begge merkene. Armen må stå stille når motorene slipper.
- Først etter alle kontrollene slår du av og skyver klossen til 1 innen 1 mm med en myk remse. Fjern remsen fra siden. Gjenta startsjekkene. Krev **tre flyttinger uten hjelp**. Bunnen skal være ≥10 mm over bordet under svingen og treffe bordet før kloen åpner. Klossen skal stå oppreist innen 6 mm fra 2. Åpen klo skal tilbake til 1 innen 3 mm, stagene innen 3 mm fra vannrett. Sjekk føttene og startverdiene. Slå av mellom forsøkene. Flytt bare klossen tilbake.

Ved glipp, sig, feil bevegelse, gnissing, stans, forskjøvet fot eller annen feil, trykk **Back** straks. Motorene kan slippe ved feil eller strømbrudd. Ikke fang armen eller klossen. Vent til alt står stille, slå av og sett tilbake støtten. Rett feilen og begynn igjen uten last. **Check block and home** betyr bare at programmet nådde siste kontroll.

## Русский

**Только для взрослого.** Нужна штатная прошивка LEGO EV3. Если что-то не совпадает или остановка вызывает сомнения, выключите питание и пропустите проверку моторов.

1. Оставьте D свободным. При выключенном питании проследите каждый кабель. Проверка типов не различает два больших мотора. **A средний захват · B большой подъём · C большой поворот · 1 касание · 3 цвет**. Оставьте D свободным и при запуске. Проверка без груза тормозит и отпускает A–D даже без нажатия Enter.
2. Шаги 183–185 выполняйте при выключенном питании. Отложите оба груза. Поддерживайте мотор A за корпус, пока помощник убирает прокладку и подставку. Установите тяги горизонтально при открытом захвате и слегка нажатом датчике касания. Уберите руку в сторону. Если стрела сместилась сама, не включайте питание, верните подставку и прокладку и пропустите проверку.
3. Включите EV3 и откройте **Brick Apps → Port View**. Проверьте, что датчик касания 1 нажат, а отражённый свет на 3 не ниже 32 %. При отклонении выключите EV3. Не поднимайте стрелу в поисках света. Проверьте порты. Нажмите **Back**, маленькую кнопку слева под экраном. Должно открыться меню без движения моторов. Так проверяется только кнопка.

### Передача без запуска

На ПК нужны Python 3.10 или новее, Git и доступ к EV3 по USB. Откройте [папку проекта](../../). Закройте другие программы для EV3 и подключите USB. Вместо BRICK_ID укажите 12 знаков из **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb robot-arm BRICK_ID
```

До запуска сохраните старый журнал `PyRBF/Samples.bin`. Он может быть перезаписан даже при ошибке проверки.

Дождитесь **Verified**. Программа проверит стандартное подключение и сверит записанный файл с исходным. При ошибке не запускайте старую копию. Отключите USB до начала движения.

### Проверка без груза

Освободите всю зону движения и держитесь подальше от шестерён. При отпускании моторов механизм может опуститься. Нужен безопасный доступ к Back. Перед проверкой без груза поставьте камеру перед захватом вдоль руки, как на втором рисунке шага 189. Совместите миллиметровую шкалу с кончиками пальцев вне зоны поворота. Снимите на видео зазор и высоту захвата.
Сравните первое движение каждого мотора с шагами 188 и 189.

- **C** поворачивает стрелу на 10° от EV3, затем обратно к датчику касания.
- **B** опускает стрелу на 6°.
- **A** закрывает и открывает пустой захват. Затем B поднимает стрелу обратно в горизонталь.

Программа замечает, что мотор не вращается. Она не видит, в какую сторону движется стрела. Если стрела поворачивается не туда или B и C перепутаны, датчик касания должен остаться нажатым, и проверка закончится после первого движения. Неверное направление подъёма не обнаружит ни один датчик. Это можете увидеть только вы. Из открытого положения пустой захват сначала закрывается, в какую бы сторону ни вращался A. Свет может оставаться ярким и при наклоне на несколько градусов вверх или вниз.

Если механизм движется не туда, трётся или застрял, сразу нажмите **Back**. Программу останавливает прошивка. Сам пример не опрашивает Back. Дождитесь полной остановки, выключите питание и верните механизм в исходное положение.

Перед нажатием Enter убедитесь на глаз, что стрела остаётся горизонтальной без поддержки. Яркий свет возможен и при наклоне. При смещении выключите питание, дождитесь остановки и верните подставку и прокладку. Никогда не придерживайте стрелу при включённом питании. Всё время следите за движением механизма. «Returned» означает лишь, что датчик касания снова нажат, а свет снова яркий. Это не доказывает ни верное направление, ни горизонтальное положение.

Выберите **File Navigation → PyRBF → RobotArm** и удерживайте **Enter** при открытии. Движение может начаться сразу. Программа читает Enter один раз. Отпускание кнопки **не** остановит моторы.

### FoamMove · отдельное испытание для взрослого

**Сначала пройдите проверку RobotArm без груза.** Используйте только что проверенную сборку и подключение. Уберите грузы LEGO, рулоны и кубики. Это опыт под наблюдением. Датчики не видят проскальзывание, захват и горизонтальность. При сомнении оставьте стрелу на подставке с выключенным питанием.

1. Нужен твёрдый горизонтальный нескользкий стол. Выключите питание и отметьте все восемь ножек. Поставьте метку **1** под центром открытого захвата в 113 мм от оси поворота. Для метки **2** отмерьте 49 мм поперёк от EV3 и 12 мм назад к оси. Точность крестиков 1 мм. Освободите всю дугу 26° и место под ней, в том числе за красной зоной шага 190.
2. Возьмите сухой мягкий поролон **43 мм между губками × 46 мм вдоль стрелы × 52 мм в высоту**, допуск 0,5 мм, **2–2,5 г**. Взвесьте его и отметьте центр сверху. Отключите питание и поддерживайте запястье за корпус мотора A. Мягким шаблоном проверьте свободный ход без груза у обеих меток. Держите руки вдали от захвата. Не крутите шестерни силой.
3. Отключите питание. Установите блок по центру метки 1 над мягким ковриком. Поддерживая мотор A за корпус, плавно опустите раскрытые пальцы вокруг блока на измеренную высоту (на 6° вниз). При сопротивлении остановитесь. Инструментом с мягкой накладкой закройте захват до зазора из проверки без груза (28–39 мм). Поддерживая запястье, приподнимите его на 10 мм. Все четыре конца должны удерживать блок вертикально 15 с без скольжения. Отведите всех в сторону и плавно уберите опору на 15 с. Убедитесь в неподвижности, снова подоприте и проверьте свободное отпускание. При заедании, проседании без опоры, качании или натяжении кабеля прекратите опыт.

На том же ПК передайте второй файл без запуска. Захват оставьте пустым.

```sh
python -m examples.send_checked --usb --foam robot-arm BRICK_ID
```

Дождитесь **Verified**, отсоедините USB и выключите питание. Перед каждым запуском проверьте положение и датчики по шагам 184–186. Не подключайте USB. Пальцы кривошипа и тяги должны быть горизонтальны без опоры, датчик 1 слегка нажат, свет на 3 ≥32 %. Проверьте безопасный доступ к Back.

- Откройте **File Navigation → PyRBF → FoamMove**, удерживая Enter. При **Enter off. Hold UP** отпустите Enter и в течение 3 с зажмите ↑ до конца работы. Программа проверяет ↑ только между движениями. **Back** останавливает сразу.
- Испытайте Back при первом повороте без груза. Выключите питание, верните механизм в исходное положение и трижды пройдите весь путь без груза. C поворачивает на 10° и возвращается, B опускает, A закрывает, B поднимает, C поворачивает на 26°, B опускает, A открывает, B поднимает, C возвращается. Проверьте устойчивость, кабели и обе метки. После отпускания моторов стрела должна остаться на месте.
- Только после всех проверок выключите питание и мягкой полоской сдвиньте блок к метке 1 с точностью 1 мм. Уберите полоску сбоку. Повторите проверки запуска. Нужны **три переноса без помощи**. Дно проходит ≥10 мм над столом и касается его до раскрытия захвата. Блок остаётся стоять в пределах 6 мм от метки 2. Открытый захват возвращается к метке 1 с точностью 3 мм, тяги отклоняются от горизонтали не более чем на 3 мм. Проверьте ножки и исходные показания. Между попытками выключайте питание и возвращайте только блок.

При скольжении, проседании, неверном движении, трении, заедании, смещении ножек или иной ошибке сразу нажмите **Back**. При сбое или потере питания моторы могут отпустить механизм. Не ловите стрелу или блок. Дождитесь полной остановки, выключите питание и верните подставку. Устраните причину и начните с проверки без груза. **Check block and home** означает лишь достижение последней проверки программы.

## Deutsch

**Nur für Erwachsene.** Verwende die Originalfirmware von LEGO EV3. Bei Fehlern oder unsicherem Stopp schalte aus und überspringe den Motortest.

1. Lass D frei. Verfolge bei ausgeschaltetem EV3 jedes Kabel. Der Scan prüft die Typen, kann die beiden großen Motoren aber nicht unterscheiden. **A mittel Greifer · B groß Hub · C groß Schwenken · 1 Berührung · 3 Farbe**. Lass D auch beim Start frei. Der Leertest bremst A–D und gibt sie wieder frei, auch ohne Enter.
2. Lass den EV3 in Schritt 183–185 aus. Lege beide Lasten beiseite. Stütze Motor A am Gehäuse, während ein Helfer die Einlage und die Stütze entfernt. Stelle die Lenker waagerecht, den Greifer offen und den Berührungssensor gerade gedrückt ein. Ziehe die Hand zur Seite weg. Bewegt sich der Arm von selbst, lass den EV3 aus, setze Stütze und Einlage wieder ein und verzichte auf den Test.
3. Schalte ein und öffne **Brick Apps → Port View**. Prüfe, ob Berührungssensor 1 gedrückt ist und 3 mindestens 32 % Reflexion zeigt. Bei Abweichung ausschalten. Hebe den Arm nie zur Lichtsuche an. Prüfe die Anschlüsse. Drücke **Back**, die kleine Taste links unter dem Bildschirm. Das Menü muss ohne Bewegung wieder erscheinen. Das prüft nur die Taste.

### Übertragen ohne Start

Am PC brauchst du Python ab 3.10, Git und USB-Zugriff auf den EV3. Öffne den [Projektordner](../../). Schließe andere EV3-Programme und verbinde das USB-Kabel. Ersetze BRICK_ID durch die zwölf Zeichen aus **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb robot-arm BRICK_ID
```

Sichere vor dem Start die bisherige Datei `PyRBF/Samples.bin`. Sie kann auch bei einer fehlgeschlagenen Prüfung überschrieben werden.

Warte auf **Verified**. Das Werkzeug prüft die Standardbelegung und liest die gespeicherte Datei zum Vergleich zurück. Starte bei Fehlern keine ältere Kopie. Ziehe vor jeder Bewegung das USB-Kabel ab.

### Test ohne Last

Halte den Bewegungsbereich frei und Abstand zu Zahnrädern. Beim Freigeben der Motoren können Teile absinken. Back muss sicher erreichbar sein. Richte die Kamera vor dem Leertest von vorn längs des Arms aus wie auf Bild 2 in Schritt 189. Richte eine Millimeterskala außerhalb des Schwenkbereichs an den Fingerspitzen aus. Filme den Abstand der Backen und die Greifhöhe.
Vergleiche die erste Bewegung jedes Motors mit Schritt 188 und 189.

- **C** schwenkt den Arm 10° vom EV3 weg und dann zurück zum Berührungssensor.
- **B** senkt den Arm um 6°.
- **A** schließt und öffnet den leeren Greifer. Danach hebt B den Arm zurück in die Waagerechte.

Das Programm erkennt einen Motor, der sich nicht dreht. Es sieht nicht, in welche Richtung sich der Arm bewegt. Schwenkt der Arm falsch herum oder sind B und C vertauscht, sollte der Berührungssensor gedrückt bleiben und der Test nach dieser ersten Bewegung enden. Kein Sensor erkennt, wenn der Hub in die falsche Richtung geht. Das siehst nur du. Aus der offenen Stellung schließt sich der leere Greifer zuerst, egal in welche Richtung A dreht. Das Licht kann auch einige Grad über oder unter der Waagerechten hell bleiben.

Drücke bei falscher Richtung, Reiben oder Blockieren sofort **Back**. Die Firmware beendet das Programm. Das Beispiel fragt Back nicht ab. Warte, bis alles stillsteht. Schalte vor dem Zurückstellen in die gezeigte Startlage aus.

Prüfe direkt vor Enter mit eigenen Augen, ob der Arm ohne Hilfe waagerecht bleibt. Auch bei geneigtem Arm kann der Lichtwert hoch sein. Bei Versatz ausschalten, Stillstand abwarten und Stütze und Einlage wieder einsetzen. Stütze den Arm nie bei eingeschaltetem EV3. Beobachte die Bewegung durchgehend. „Returned“ heißt nur, dass der Berührungssensor wieder gedrückt und das Licht wieder hell ist. Es beweist weder die Richtung noch einen waagerechten Arm.

Wähle **File Navigation → PyRBF → RobotArm** und halte **Enter** beim Öffnen gedrückt. Die Bewegung kann sofort beginnen. Das Programm fragt Enter einmal ab. Loslassen stoppt die Motoren **nicht**.

### FoamMove · separater Versuch für Erwachsene

**Zuerst RobotArm ohne Last abschließen.** Verwende nur den eben geprüften Aufbau und dieselbe Verkabelung. Lege LEGO-Lasten, Rollen und Würfel zur Seite. Dieser Versuch erfordert Aufsicht. Die Sensoren erkennen weder Rutschen noch Halt oder waagerechte Lage. Im Zweifel bleibt der Arm ausgeschaltet und abgestützt.

1. Nimm einen festen, waagerechten, rutschfesten Tisch. Schalte aus und markiere alle acht Füße. Setze Marke **1** unter die Mitte des offenen Greifers, 113 mm von der Drehachse. Gehe für **2** quer 49 mm vom EV3 weg und 12 mm zurück zur Achse. Markiere die Mittelpunkte auf 1 mm genau. Räume den gesamten Bogen von 26° und den Raum darunter frei, auch außerhalb des roten Feldes in Schritt 190.
2. Nimm einen trockenen, weichen, offenporigen Schaumstoffblock **43 mm zwischen den Backen × 46 mm längs des Arms × 52 mm hoch**, jeweils auf 0,5 mm genau, **2–2,5 g**. Wiege ihn. Markiere die Mitte oben. Trenne die Stromversorgung und stütze das Handgelenk am Gehäuse von Motor A. Prüfe den freien Weg ohne Last mit einer weichen Schablone an beiden Marken. Hände weg vom Greifer. Keine Gewalt an Zahnrädern.
3. Trenne die Stromversorgung. Zentriere den Block auf Markierung 1 über einer weichen Matte. Stütze Motor A am Gehäuse und senke die offenen Backen vorsichtig um den Block auf die gemessene Greifhöhe (6° nach unten). Stoppe bei Widerstand. Schließe die Backen mit einem gepolsterten Werkzeug auf den Abstand aus dem Leertest (28–39 mm). Hebe das gestützte Handgelenk um 10 mm. Alle vier Spitzen müssen den Block 15 s aufrecht ohne Rutschen halten. Halte alle fern und nimm die Stütze vorsichtig für 15 s weg. Alles muss stillstehen. Stütze erneut und prüfe das freie Lösen. Bei Klemmen, Absinken ohne Stütze, Kippeln oder Kabelzug abbrechen.

Nutze denselben PC und den leeren Greifer. Übertrage die zweite Datei ohne Start.

```sh
python -m examples.send_checked --usb --foam robot-arm BRICK_ID
```

Warte auf **Verified**, ziehe USB ab und schalte aus. Prüfe vor jedem Start die Stellung und Sensoren wie in 184–186. Lass USB abgezogen. Prüfe waagerechte Kurbelstifte und Lenker ohne Stütze, Tastsensor 1 gerade gedrückt und Licht auf 3 ≥32 %. Back muss sicher erreichbar sein.

- Öffne **File Navigation → PyRBF → FoamMove** mit gedrücktem Enter. Bei **Enter off. Hold UP** lass Enter los und halte innerhalb von 3 s ↑ bis zum Ende gedrückt. Die Abfrage erfolgt nur zwischen Bewegungen. **Back** stoppt sofort.
- Teste Back bei der ersten leeren Drehung. Schalte aus, setze den Arm zurück und fahre dreimal die ganze Strecke ohne Last. C dreht um 10° und zurück, B senkt, A schließt, B hebt, C dreht um 26°, B senkt, A öffnet, B hebt frei und C kehrt zurück. Prüfe Stand, Kabel und beide Marken. Der Arm muss nach Motorfreigabe stehen bleiben.
- Erst nach allen Prüfungen ausschalten und den Block mit einem weichen Streifen auf 1 mm genau zu Marke 1 schieben. Streifen seitlich entfernen. Wiederhole die Startprüfungen. Verlange **drei Durchgänge ohne Hilfe**. Die Unterseite bleibt beim Schwenken ≥10 mm über dem Tisch und setzt vor dem Öffnen auf. Der Block steht aufrecht innerhalb von 6 mm um Marke 2. Der offene Greifer kehrt auf 3 mm genau zu Marke 1 zurück, die Lenker weichen höchstens 3 mm von der Waagerechten ab. Prüfe Füße und Startwerte. Zwischen den Läufen ausschalten und nur den Block zurücksetzen.

Bei Rutschen, Absinken, falscher Bewegung, Reiben, Blockieren, verrutschten Füßen oder anderem Fehler sofort **Back** drücken. Bei Fehler oder Stromausfall können die Motoren loslassen. Arm oder Block nie auffangen. Stillstand abwarten, ausschalten und Stütze einsetzen. Ursache beheben und wieder mit den Leertests beginnen. **Check block and home** meldet nur das Erreichen der letzten Programmprüfung.
