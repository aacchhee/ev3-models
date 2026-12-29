# COR3 · EV3

[English](#english) · [Norsk bokmål](#norsk-bokmål) · [Русский](#русский) · [Deutsch](#deutsch)

## English

**Adult only.** Use the original LEGO EV3 firmware. If any check fails or the stop is uncertain, keep power off and skip the motor test.

1. Power off. Trace each cable by hand. The scan checks types and cannot tell the two large motors apart. **A medium tool · B large on the button side · C large on the colour side · 1 bumper · 4 floor colour**. The bumper sits on the button side, the colour sensor on the colour side. Leave D empty before power and through launch.
2. Steps 112 / 128 / 136. Return the empty tool to the start mark, 34° forward of vertical. Clear the level floor in both directions. The bumper is sampled only twice.
3. Switch on and open **Brick Apps → Port View**. Check the ports. Press **Back**, the small button just below the screen on the left. Confirm the menu returns without motion. This checks the button only.

### Send without starting

On a PC with Python 3.10+, Git and USB access to the EV3, open the [repository](../../) folder for these steps. Close other EV3 programs and connect USB. Replace BRICK_ID with the twelve digits and letters in **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb cor3 BRICK_ID
```

Save any previous `PyRBF/Samples.bin` log before launch. Starting the program can replace it even if a check fails.

Wait for **Verified**. This checks the default wiring and reads the saved program back. On an error, do not start an older copy. Disconnect USB before moving.

### Empty check

Keep everyone outside the swept area and away from gears. Allow for a drop when power releases. Only proceed if Back is safely reachable.
If the bumper stays clear, expect a 30° wheel roll, a 15° tool dip and return, then 30° in reverse.
The program does not notice a wheel or tool motor that turns the wrong way. Watch the first movement of each.

For wrong motion, rubbing or a stall press **Back** immediately. The firmware stops the program. The example does not poll Back. Stay clear until everything settles. Power off before returning the arm to the start mark.

Select **File Navigation → PyRBF → COR3**. Hold **Enter** while you start it. Motion can begin immediately. The program reads Enter once. Releasing it does **not** stop the motors.

## Norsk bokmål

**Kun voksne.** Bruk original LEGO EV3-fastvare. Ved feil eller usikker stopp skal strømmen være av. Hopp over motortesten.

1. Slå av. Følg hver kabel for hånd. Skanningen sjekker typer, men skiller ikke de to store motorene fra hverandre. **A mellomstor verktøy · B stor på knappsiden · C stor på fargesiden · 1 støtfanger · 4 gulvfarge**. Støtfangeren sitter på knappsiden, fargesensoren på fargesiden. La D stå tom før du slår på og under start.
2. Trinn 112 / 128 / 136. Still det tomme verktøyet på startmerket, 34° frem fra loddrett. Rydd flatt gulv foran og bak. Støtfangeren leses bare to ganger.
3. Slå på og åpne **Brick Apps → Port View**. Sjekk portene. Trykk på **Back**, den lille knappen rett under skjermen til venstre. Menyen skal komme tilbake uten bevegelse. Dette tester bare knappen.

### Overføring uten start

Bruk en PC med Python 3.10 eller nyere, Git og USB-tilgang til EV3. Åpne [prosjektmappen](../../). Lukk andre EV3-programmer og koble til USB. Bytt ut BRICK_ID med de tolv tegnene i **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb cor3 BRICK_ID
```

Lagre den gamle loggen `PyRBF/Samples.bin` før start. Den kan bli overskrevet selv om en kontroll feiler.

Vent på **Verified**. Verktøyet sjekker standardkoblingen og leser tilbake programmet. Ved feil skal du ikke starte en eldre kopi. Koble fra USB før bevegelse.

### Test uten last

Hold alle unna tannhjul og hele bevegelsesområdet. Deler kan falle når motorene slipper. Du må nå Back trygt.
Med fri støtfanger skal hjulene rulle 30° frem, verktøyet senkes 15° og gå tilbake, og hjulene rulle 30° bakover.
Programmet merker ikke om et hjul eller verktøymotoren går feil vei. Følg med på den første bevegelsen til hver motor.

Ved feil retning, gnissing eller låsing trykker du **Back** straks. Fastvaren stopper programmet. Eksemplet leser ikke Back. Hold avstand til alt står stille. Slå av før du stiller armen tilbake på startmerket.

Velg **File Navigation → PyRBF → COR3**. Hold **Enter** inne ved start. Bevegelse kan begynne straks. Knappen leses én gang. Å slippe den stopper **ikke** motorene.

## Русский

**Только для взрослого.** Нужна штатная прошивка LEGO EV3. Если что-то не совпадает или остановка вызывает сомнения, выключите питание и пропустите проверку моторов.

1. При выключенном питании проследите каждый кабель. Проверка типов не различает два больших мотора. **A средний насадка · B большой со стороны кнопки · C большой со стороны датчика цвета · 1 бампер · 4 цвет пола**. Со стороны кнопки стоит бампер, с другой стороны датчик цвета. Оставьте D свободным до включения и при запуске.
2. Шаги 112 / 128 / 136. Верните пустую насадку к стартовой метке, 34° вперёд от вертикали. Освободите ровный пол спереди и сзади. Бампер проверяется лишь дважды.
3. Включите EV3 и откройте **Brick Apps → Port View**. Проверьте порты. Нажмите **Back**, маленькую кнопку слева под экраном. Должно открыться меню без движения моторов. Так проверяется только кнопка.

### Передача без запуска

На ПК нужны Python 3.10 или новее, Git и доступ к EV3 по USB. Откройте [папку проекта](../../). Закройте другие программы для EV3 и подключите USB. Вместо BRICK_ID укажите 12 знаков из **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb cor3 BRICK_ID
```

До запуска сохраните старый журнал `PyRBF/Samples.bin`. Он может быть перезаписан даже при ошибке проверки.

Дождитесь **Verified**. Программа проверит стандартное подключение и сверит записанный файл с исходным. При ошибке не запускайте старую копию. Отключите USB до начала движения.

### Проверка без груза

Освободите всю зону движения и держитесь подальше от шестерён. При отпускании моторов механизм может опуститься. Нужен безопасный доступ к Back.
При свободном бампере колёса повернутся на 30° вперёд, насадка опустится на 15° и вернётся, затем колёса повернутся на 30° назад.
Программа не замечает, если колесо или мотор насадки вращается не в ту сторону. Следите за первым движением каждого мотора.

Если механизм движется не туда, трётся или застрял, сразу нажмите **Back**. Программу останавливает прошивка. Сам пример не опрашивает Back. Дождитесь полной остановки, выключите питание и верните плечо к стартовой метке.

Выберите **File Navigation → PyRBF → COR3**. При запуске удерживайте **Enter**. Движение может начаться сразу. Кнопка читается один раз. Её отпускание **не** остановит моторы.

## Deutsch

**Nur für Erwachsene.** Verwende die Originalfirmware von LEGO EV3. Bei Fehlern oder unsicherem Stopp schalte aus und überspringe den Motortest.

1. Verfolge bei ausgeschaltetem EV3 jedes Kabel. Der Scan prüft die Typen, kann die beiden großen Motoren aber nicht unterscheiden. **A mittel Werkzeug · B groß auf der Tasterseite · C groß auf der Farbseite · 1 Stoßfänger · 4 Bodenfarbe**. Der Stoßfänger sitzt auf der Tasterseite, der Farbsensor auf der Farbseite. Lass D vor dem Einschalten und beim Start frei.
2. Schritte 112 / 128 / 136. Leeres Werkzeug auf die Startmarke stellen, 34° nach vorn aus der Senkrechten. Ebene Fläche vorne und hinten freihalten. Der Stoßfänger wird nur zweimal abgefragt.
3. Schalte ein und öffne **Brick Apps → Port View**. Prüfe die Anschlüsse. Drücke **Back**, die kleine Taste links unter dem Bildschirm. Das Menü muss ohne Bewegung wieder erscheinen. Das prüft nur die Taste.

### Übertragen ohne Start

Am PC brauchst du Python ab 3.10, Git und USB-Zugriff auf den EV3. Öffne den [Projektordner](../../). Schließe andere EV3-Programme und verbinde das USB-Kabel. Ersetze BRICK_ID durch die zwölf Zeichen aus **Settings → Brick Info → ID**.

```sh
python -m pip install -r requirements.txt .
python -m examples.send_checked --usb cor3 BRICK_ID
```

Sichere vor dem Start die bisherige Datei `PyRBF/Samples.bin`. Sie kann auch bei einer fehlgeschlagenen Prüfung überschrieben werden.

Warte auf **Verified**. Das Werkzeug prüft die Standardbelegung und liest die gespeicherte Datei zum Vergleich zurück. Starte bei Fehlern keine ältere Kopie. Ziehe vor jeder Bewegung das USB-Kabel ab.

### Test ohne Last

Halte den Bewegungsbereich frei und Abstand zu Zahnrädern. Beim Freigeben der Motoren können Teile absinken. Back muss sicher erreichbar sein.
Bei freiem Stoßfänger rollen die Räder 30° vor, das Werkzeug senkt sich um 15° und kehrt zurück, die Räder rollen 30° zurück.
Das Programm bemerkt nicht, wenn ein Rad oder der Werkzeugmotor falsch herum dreht. Beobachte die erste Bewegung jedes Motors.

Drücke bei falscher Richtung, Reiben oder Blockieren sofort **Back**. Die Firmware beendet das Programm. Das Beispiel fragt Back nicht ab. Warte, bis alles stillsteht. Schalte aus, bevor du den Arm auf die Startmarke zurückstellst.

Wähle **File Navigation → PyRBF → COR3**. Halte **Enter** beim Start gedrückt. Die Bewegung kann sofort beginnen. Die Taste wird einmal abgefragt. Loslassen stoppt die Motoren **nicht**.
