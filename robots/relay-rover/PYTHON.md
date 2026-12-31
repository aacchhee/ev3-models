# Relay Rover · [relay.py](relay.py)

![3 · 4 · 250 mm · 60 mm](lane.svg)

```sh
python -m examples relay-rover --steps
python -m examples relay-rover --api
```

```python
from models import robot_for

Rover = robot_for("relay-rover", left="B", right="C", touch=1, color=3, ultrasonic=4)
```

## English

Download relay.py from Model files at the bottom of the page and choose Open code in Brick Studio.

Put a straight black stripe 20 mm wide on a light floor. Line up the colour sensor on the left edge, black on its right.

Stand a parked robot at the other end with two stiff card faces 160 × 120 mm, upright and square to the lane. Centre them 116 mm above the floor and 60 mm apart.

With power off, put two folded card spacers at the outer edges of the back plate. Make the clear depth 60 mm from face to face. Add two loose paper guides outside the beam. Slide the front card between them. Try lifting it by its tab without rocking the back card.

Check EV3 Port View before each run. Aim for reflected light 40–50 on the edge, under 20 on black and over 70 on white. Read about 25 cm with the flag down and 31 cm with it up. Reset it. Keep other sonar units off. Leave a metre of clear floor.

Tape the back card to that robot. Slide the front card straight up by a tab only at «Lift flag». Keep hands above the beam.

Start 250 mm from the front card, measured from the eyes. Run relay.py and tap the rear bumper at «Tap bumper». Release within 0.4 s.

At «Pass baton», give the next team the paper baton. Only their flag can give the agreed reply. Keep the lane clear of other moving objects.

The commands above run the Python example offline. It needs the switch down on its first reading. The Studio file waits for a tap. Both check for a 45–75 mm increase three times. They recognise the agreed signal, so keep moving hands, loose signs and other players out of the beam.

## Norsk bokmål

Last ned relay.py fra Modellfiler nederst på siden og velg Åpne kode i Brick Studio.

Legg en rett, svart stripe på 20 mm på et lyst gulv. Sett fargesensoren på venstre kant med svart til høyre.

Sett en parkert robot i enden med to stive kartongplater på 160 × 120 mm, loddrett og på tvers av banen. Sett midten 116 mm over gulvet og platene 60 mm fra hverandre.

Med strømmen av fester du to brettede avstandsstykker ytterst på bakplaten. Ha 60 mm fra forside til forside. Lag to løse papirføringer utenfor strålen. Skyv frontplaten mellom dem. Prøv å løfte den etter fliken uten å røre bakplaten.

Sjekk Port View på EV3 før hver tur. Sikt mot reflektert lys på 40–50 ved kanten, under 20 på svart og over 70 på hvitt. Se etter omtrent 25 cm med flagget nede og 31 cm med det oppe. Senk det igjen. Slå av andre ultralydsensorer. La en meter av gulvet være fri.

Fest den bakerste platen til roboten med teip. Trekk den fremste rett opp etter en flik først ved «Lift flag». Hold hendene over strålen.

Start 250 mm fra fremste plate målt fra øynene. Kjør relay.py og trykk kort på støtfangeren bak ved «Tap bumper». Slipp innen 0,4 s.

Gi neste lag papirstafettpinnen ved «Pass baton». Bare flagget deres skal gi svaret. Hold andre ting i bevegelse unna banen.

Kommandoene over kjører Python-eksemplet uten robot. Bryteren må være inne ved første måling. Studio-filen venter på et trykk. Begge ser etter en økning på 45–75 mm tre ganger. De kjenner igjen avtalt signal, så hold hender, løse skilt og andre spillere unna strålen.

## Русский

Скачайте relay.py в разделе «Файлы модели» внизу страницы и выберите «Открыть код» в Brick Studio.

На светлом полу сделайте прямую чёрную полосу шириной 20 мм. Поставьте датчик цвета над левым краем, чёрное справа.

На другом конце поставьте робота с двумя жёсткими картонками 160 × 120 мм поперёк дорожки. Закрепите их вертикально с центром в 116 мм над полом, одну за другой через 60 мм.

Выключите питание. По краям задней пластины закрепите две распорки из сложенного картона. От передней поверхности одной пластины до передней поверхности другой должно быть 60 мм. Добавьте две свободные бумажные направляющие вне луча. Вставьте переднюю пластину между ними. Поднимите её за язычок, не качая заднюю.

Перед каждым запуском откройте Port View на EV3. Отражённый свет на краю должен быть 40–50, на чёрном меньше 20, на белом больше 70. Проверьте расстояние около 25 см с опущенным флажком и 31 см с поднятым. Опустите его. Выключите другие ультразвуковые датчики. Освободите метр пола.

Приклейте заднюю картонку к роботу. Только по сигналу «Lift flag» поднимите переднюю за язычок строго вверх. Держите руки выше луча.

Отмерьте от глазков 250 мм до передней картонки. Запустите relay.py и по сигналу «Tap bumper» нажмите задний бампер. Отпустите за 0,4 с.

По сигналу «Pass baton» передайте бумажную палочку следующей команде. Отвечать должен только их флажок. Уберите с дорожки другие движущиеся предметы.

Команды выше запускают пример Python без робота. При первом чтении кнопка должна быть нажата. Файл Studio ждёт нажатия. Обе программы трижды проверяют увеличение на 45–75 мм. Они распознают условный сигнал, поэтому уберите из луча руки, незакреплённые таблички и других игроков.

## Deutsch

Lade relay.py unten auf der Seite unter Modelldateien herunter und wähle in Brick Studio „Code öffnen“.

Klebe einen geraden, 20 mm breiten schwarzen Streifen auf hellen Boden. Setze den Farbsensor auf die linke Kante, Schwarz rechts.

Stelle ans Ende einen geparkten Roboter mit zwei festen Kartons von 160 × 120 mm senkrecht und quer zur Bahn. Ihre Mitte liegt 116 mm über dem Boden, ihr Abstand beträgt 60 mm.

Befestige bei ausgeschaltetem Gerät zwei gefaltete Abstandhalter an den Außenkanten der hinteren Karte. Miss 60 mm von Vorderseite zu Vorderseite. Baue außen zwei lockere Papierführungen. Schiebe die vordere Karte dazwischen. Hebe sie an der Lasche an, ohne die hintere zu bewegen.

Prüfe vor jedem Lauf in Port View am EV3 die Lichtwerte. Ziel sind 40–50 an der Kante, unter 20 auf Schwarz und über 70 auf Weiß. Die Entfernung soll etwa 25 cm mit Fahne unten und 31 cm mit Fahne oben sein. Senke sie wieder. Schalte andere Ultraschallsensoren aus. Halte einen Meter Boden frei.

Klebe die hintere Karte am Roboter fest. Ziehe die vordere erst bei „Lift flag“ an einer Lasche gerade hoch. Halte die Hände über dem Strahl.

Miss von den Augen 250 mm bis zur vorderen Karte. Starte relay.py und tippe bei „Tap bumper“ auf den Heckbügel. Lass ihn binnen 0,4 s los.

Gib bei „Pass baton“ den Papierstab an das nächste Team. Nur dessen Fahne soll antworten. Halte andere bewegliche Gegenstände von der Bahn fern.

Die Befehle oben führen das Python-Beispiel ohne Roboter aus. Der Taster muss bei der ersten Messung gedrückt sein. Die Studio-Datei wartet auf einen Druck. Beide prüfen dreimal auf eine Zunahme um 45–75 mm. Sie erkennen das vereinbarte Signal. Halte Hände, lose Schilder und andere Spieler aus dem Strahl.
