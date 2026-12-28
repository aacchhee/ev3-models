# RobotArm · EV3

[English](#english) · [Norsk bokmål](#norsk-bokmål) · [Русский](#русский) · [Deutsch](#deutsch)

## English

**Adult only.** Use the original LEGO EV3 firmware. If any check fails or the stop is uncertain, keep power off and skip the motor test.

1. Power off. Leave D empty. Trace each cable by hand. The scan checks types and cannot tell the two large motors apart. **A medium grip · B large lift · C large base · 1 touch · 3 colour**. Keep D empty through launch. The final stop brakes and releases A–D even if you skip Enter.
2. Keep the power off for steps 183–185. Set both loads aside. Support A by the casing while a helper removes the spacer and stand. Set the links level, jaws open and switch just pressed. Let go from the side. If the arm moves on its own, keep power off, restore the supports and skip the test.
3. Switch on and open **Brick Apps → Port View**. Check that touch 1 is pressed and reflected light on 3 is at least 32%. If either check fails, switch off. Never lift the arm to seek light. Check the ports. Press **Back**, the small button just below the screen on the left. Confirm the menu returns without motion. This checks the button only.

### Send without starting

On a PC with Python 3.10+, Git and USB access to the EV3, open the [repository](../../) folder for these steps. Close other EV3 programs and connect USB. Replace BRICK_ID with the twelve digits and letters in **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb robot-arm BRICK_ID
```

Save any previous `PyRBF/Samples.bin` log before launch. Starting the program can replace it even if a check fails.

Wait for **Verified**. This checks the default wiring and reads the saved program back. On an error, do not start an older copy. Disconnect USB before moving.

### Empty check

Keep everyone outside the swept area and away from gears. Allow for a drop when power releases. Only proceed if Back is safely reachable.
Compare the first move of each motor with steps 188 and 189.

- **C** swings the arm 10° away from the EV3, then back to the switch.
- **B** lowers the arm by 6°.
- **A** closes the empty jaws and reopens them. B then lifts the arm back to level.

The program notices a motor that does not turn. It cannot see which way the arm moves. If the base turns the wrong way or B and C are swapped, the switch should stay pressed and end the test after that first move. No sensor detects a lift that moves the wrong way, so your eyes are the only check. From the open pose the empty jaws close first whichever way A turns. The light can stay bright several degrees above or below level.

For wrong motion, rubbing or a stall press **Back** immediately. The firmware stops the program. The example does not poll Back. Stay clear until everything settles. Power off before resetting to the illustrated start.

Immediately before Enter, check by eye that the arm is still level with no support. A bright reading can also occur off level. If the arm shifts, switch off, wait for it to settle and restore support. Never steady it while powered. Watch actual motion throughout. “Returned” only means that the switch and the light reading are back. It does not prove the directions or a level arm.

Select **File Navigation → PyRBF → RobotArm**. Holding **Enter** to open it can start motion immediately. It reads Enter once. Releasing it does **not** stop the motors.

## Norsk bokmål

**Kun voksne.** Bruk original LEGO EV3-fastvare. Ved feil eller usikker stopp skal strømmen være av. Hopp over motortesten.

1. Slå av. La D stå tom. Følg hver kabel for hånd. Skanningen sjekker typer, men skiller ikke de to store motorene. **A mellomstor klo · B stor løft · C stor sokkel · 1 trykk · 3 farge**. La D stå tom også ved start. Sluttstoppen bremser og slipper A–D selv uten Enter.
2. Hold strømmen av i trinn 183–185. Legg begge lastene til side. Støtt A i motorhuset mens en hjelper fjerner mellomlegget og støtten. Hold bjelkene vannrette med åpen klo og bryteren så vidt inne. Trekk hånden til siden. Hvis armen beveger seg av seg selv, la strømmen være av, sett støttene tilbake og dropp testen.
3. Slå på og åpne **Brick Apps → Port View**. Sjekk at bryteren på 1 er inne og at 3 viser minst 32 % reflektert lys. Slå av ved avvik. Ikke løft armen for å finne lys. Sjekk portene. Trykk på **Back**, den lille knappen rett under skjermen til venstre. Menyen skal komme tilbake uten bevegelse. Dette tester bare knappen.

### Overføring uten start

Bruk en PC med Python 3.10 eller nyere, Git og USB-tilgang til EV3. Åpne [prosjektmappen](../../). Lukk andre EV3-programmer og koble til USB. Bytt ut BRICK_ID med de tolv tegnene i **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb robot-arm BRICK_ID
```

Lagre den gamle loggen `PyRBF/Samples.bin` før start. Den kan bli overskrevet selv om en kontroll feiler.

Vent på **Verified**. Verktøyet sjekker standardkoblingen og leser tilbake programmet. Ved feil skal du ikke starte en eldre kopi. Koble fra USB før bevegelse.

### Test uten last

Hold alle unna tannhjul og hele bevegelsesområdet. Deler kan falle når motorene slipper. Du må nå Back trygt.
Sammenlign den første bevegelsen til hver motor med trinn 188 og 189.

- **C** svinger armen 10° bort fra EV3-klossen og så tilbake til bryteren.
- **B** senker armen 6°.
- **A** lukker og åpner den tomme kloen. Deretter løfter B armen tilbake til vannrett.

Programmet oppdager en motor som står stille. Det ser ikke hvilken vei armen beveger seg. Hvis sokkelen svinger feil vei eller B og C er byttet om, skal bryteren forbli inne og testen avsluttes etter den første bevegelsen. Ingen sensor oppdager at løftet går feil vei. Da er det bare du som kan se det. Fra åpen stilling lukker den tomme kloen seg først uansett hvilken vei A dreier. Lyset kan være sterkt også flere grader over eller under vannrett.

Ved feil retning, gnissing eller låsing trykker du **Back** straks. Fastvaren stopper programmet. Eksemplet leser ikke Back. Hold avstand til alt står stille. Slå av før du stiller tilbake til startposisjonen.

Se etter rett før Enter at armen fortsatt er vannrett uten støtte. Lyset kan være sterkt også med skrå arm. Hvis armen forskyver seg, slå av, vent til alt står stille og sett støtten tilbake. Støtt aldri armen med strømmen på. Følg bevegelsene hele tiden. «Returned» betyr bare at bryteren og lysverdien er tilbake. Det beviser verken riktig retning eller vannrett arm.

Velg **File Navigation → PyRBF → RobotArm**. Hold **Enter** inne ved start. Bevegelse kan begynne straks. Knappen leses én gang. Å slippe den stopper **ikke** motorene.

## Русский

**Только для взрослого.** Нужна штатная прошивка LEGO EV3. Если что-то не совпадает или остановка вызывает сомнения, выключите питание и пропустите проверку моторов.

1. Оставьте D свободным. При выключенном питании проследите каждый кабель. Проверка типов не различает два больших мотора. **A средний захват · B большой подъём · C большой поворот · 1 касание · 3 цвет**. Оставьте D свободным и при запуске. В конце программа тормозит и отпускает A–D даже без нажатия Enter.
2. Шаги 183–185 выполняйте при выключенном питании. Отложите оба груза. Поддерживайте A за корпус, пока помощник убирает прокладку и опору. Установите стрелу горизонтально, захват открыт, кнопка едва нажата. Уберите руку в сторону. Если стрела сместилась сама, не включайте питание, верните опоры и пропустите проверку.
3. Включите EV3 и откройте **Brick Apps → Port View**. Проверьте, что кнопка на 1 нажата, а отражённый свет на 3 не ниже 32 %. При отклонении выключите EV3. Не поднимайте стрелу в поисках света. Проверьте порты. Нажмите **Back**, маленькую кнопку слева под экраном. Должно открыться меню без движения моторов. Так проверяется только кнопка.

### Передача без запуска

На ПК нужны Python 3.10 или новее, Git и доступ к EV3 по USB. Откройте [папку проекта](../../). Закройте другие программы для EV3 и подключите USB. Вместо BRICK_ID укажите 12 знаков из **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb robot-arm BRICK_ID
```

До запуска сохраните старый журнал `PyRBF/Samples.bin`. Он может быть перезаписан даже при ошибке проверки.

Дождитесь **Verified**. Программа проверит стандартное подключение и сверит записанный файл с исходным. При ошибке не запускайте старую копию. Отключите USB до начала движения.

### Проверка без груза

Освободите всю зону движения и держитесь подальше от шестерён. При отпускании моторов механизм может опуститься. Нужен безопасный доступ к Back.
Сравните первое движение каждого мотора с шагами 188 и 189.

- **C** поворачивает стрелу на 10° от блока EV3, затем обратно к кнопке.
- **B** опускает стрелу на 6°.
- **A** закрывает и открывает пустой захват. Затем B поднимает стрелу обратно в горизонталь.

Программа замечает, что мотор не вращается. Она не видит, в какую сторону движется стрела. Если основание поворачивается не туда или B и C перепутаны, кнопка должна остаться нажатой, и проверка закончится после первого движения. Неверное направление подъёма не обнаружит ни один датчик. Это можете увидеть только вы. Из открытого положения пустой захват сначала закрывается, в какую бы сторону ни вращался A. Свет может оставаться ярким и при наклоне на несколько градусов вверх или вниз.

Если механизм движется не туда, трётся или застрял, сразу нажмите **Back**. Программу останавливает прошивка. Сам пример не опрашивает Back. Дождитесь полной остановки, выключите питание и верните механизм в исходное положение.

Перед нажатием Enter убедитесь на глаз, что стрела остаётся горизонтальной без опоры. Яркий свет возможен и при наклоне. При смещении выключите питание, дождитесь остановки и верните опору. Никогда не придерживайте стрелу при включённом питании. Всё время следите за движением механизма. «Returned» означает лишь, что кнопка снова нажата, а свет снова яркий. Это не доказывает ни верное направление, ни горизонтальное положение.

Выберите **File Navigation → PyRBF → RobotArm**. При запуске удерживайте **Enter**. Движение может начаться сразу. Кнопка читается один раз. Её отпускание **не** остановит моторы.

## Deutsch

**Nur für Erwachsene.** Verwende die Originalfirmware von LEGO EV3. Bei Fehlern oder unsicherem Stopp schalte aus und überspringe den Motortest.

1. Lass D frei. Verfolge bei ausgeschaltetem EV3 jedes Kabel. Der Scan prüft die Typen, kann die beiden großen Motoren aber nicht unterscheiden. **A mittel Greifer · B groß Hub · C groß Sockel · 1 Taster · 3 Farbe**. Lass D auch beim Start frei. Am Ende bremst das Programm A–D und gibt sie wieder frei, auch ohne Enter.
2. Lass den EV3 in Schritt 183–185 aus. Lege beide Lasten beiseite. Stütze A am Gehäuse, während ein Helfer die Einlage und die Stütze entfernt. Stelle die Balken waagerecht, den Greifer offen und den Taster gerade gedrückt ein. Ziehe die Hand zur Seite weg. Bewegt sich der Arm von selbst, lass den EV3 aus, setze die Stützen wieder ein und verzichte auf den Test.
3. Schalte ein und öffne **Brick Apps → Port View**. Prüfe, ob Taster 1 gedrückt ist und 3 mindestens 32 % Reflexion zeigt. Bei Abweichung ausschalten. Hebe den Arm nie zur Lichtsuche an. Prüfe die Anschlüsse. Drücke **Back**, die kleine Taste links unter dem Bildschirm. Das Menü muss ohne Bewegung wieder erscheinen. Das prüft nur die Taste.

### Übertragen ohne Start

Am PC brauchst du Python ab 3.10, Git und USB-Zugriff auf den EV3. Öffne den [Projektordner](../../). Schließe andere EV3-Programme und verbinde das USB-Kabel. Ersetze BRICK_ID durch die zwölf Zeichen aus **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb robot-arm BRICK_ID
```

Sichere vor dem Start die bisherige Datei `PyRBF/Samples.bin`. Sie kann auch bei einer fehlgeschlagenen Prüfung überschrieben werden.

Warte auf **Verified**. Das Werkzeug prüft die Standardbelegung und liest die gespeicherte Datei zum Vergleich zurück. Starte bei Fehlern keine ältere Kopie. Ziehe vor jeder Bewegung das USB-Kabel ab.

### Test ohne Last

Halte den Bewegungsbereich frei und Abstand zu Zahnrädern. Beim Freigeben der Motoren können Teile absinken. Back muss sicher erreichbar sein.
Vergleiche die erste Bewegung jedes Motors mit Schritt 188 und 189.

- **C** schwenkt den Arm 10° vom EV3 weg und dann zurück zum Taster.
- **B** senkt den Arm um 6°.
- **A** schließt und öffnet den leeren Greifer. Danach hebt B den Arm zurück in die Waagerechte.

Das Programm erkennt einen Motor, der sich nicht dreht. Es sieht nicht, in welche Richtung sich der Arm bewegt. Dreht der Sockel falsch herum oder sind B und C vertauscht, sollte der Taster gedrückt bleiben und der Test nach dieser ersten Bewegung enden. Kein Sensor erkennt, wenn der Hub in die falsche Richtung geht. Das siehst nur du. Aus der offenen Stellung schließt sich der leere Greifer zuerst, egal in welche Richtung A dreht. Das Licht kann auch einige Grad über oder unter der Waagerechten hell bleiben.

Drücke bei falscher Richtung, Reiben oder Blockieren sofort **Back**. Die Firmware beendet das Programm. Das Beispiel fragt Back nicht ab. Warte, bis alles stillsteht. Schalte vor dem Zurückstellen in die gezeigte Startlage aus.

Prüfe direkt vor Enter mit eigenen Augen, ob der Arm ohne Hilfe waagerecht bleibt. Auch bei geneigtem Arm kann der Lichtwert hoch sein. Bei Versatz ausschalten, Stillstand abwarten und die Stütze wieder einsetzen. Stütze den Arm nie bei eingeschaltetem EV3. Beobachte die Bewegung durchgehend. „Returned“ heißt nur, dass der Taster wieder gedrückt und das Licht wieder hell ist. Es beweist weder die Richtung noch einen waagerechten Arm.

Wähle **File Navigation → PyRBF → RobotArm**. Halte **Enter** beim Start gedrückt. Die Bewegung kann sofort beginnen. Die Taste wird einmal abgefragt. Loslassen stoppt die Motoren **nicht**.
