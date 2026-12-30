# Paddle Skiff · [heading.py](heading.py)

![12° · 43 mm](angle.svg)

```sh
python -m examples paddle-skiff --steps
python -m examples paddle-skiff --api
```

```python
from models import robot_for

Skiff = robot_for("paddle-skiff", left="B", right="C", gyro=2)
```

## English

The two commands above run offline. For a real turn use the Studio file. Reset the red feet by hand with power off.

Keep clear after starting. After one second the program takes 11 readings over five seconds. If they span more than 1°, the wheels stay still. Restart the EV3 with the boat still and try again.

Download heading.py from Model files at the bottom of the page and choose Open code in Brick Studio.

The nose is the EV3 end. For the wheels choose B, C and ↑− so that minus goes forwards.

Keep the skiff dry. Use a hard smooth floor away from edges. Lay a flat non-slip strip 300 × 120 mm, at most 1 mm thick, under both paddle wheels.

Centre one red foot of each wheel on the strip. Both black shoes must slide on the bare floor. Keep a metre free all round.

Look from the gyro towards the EV3. B is on the left and C on the right. Keep the skiff still while switching on and starting heading.py.

On paper mark the middle of the drive axle. Measure 200 mm straight ahead. Mark a second point 43 mm to its right. Keep paper out from under the sliding shoes.

Watch the nose turn 12° clockwise and back. If you see red, check for slipping feet, drift or swapped leads before you try again.

Watch where the centre line points. First aim for the right mark, then return within 12 mm of the first. Green means the gyro confirmed each heading three times within 2°. If the foot rocks or the mat shifts, stop with Back and reset.

## Norsk bokmål

De to kommandoene over kjører uten robot. Bruk Studio-filen for å svinge på gulvet. Still de røde føttene for hånd med strømmen av.

Hold avstand etter start. Etter ett sekund tar programmet 11 målinger på fem sekunder. Spriker de med mer enn 1°, står hjulene stille. Start EV3 på nytt med båten i ro og prøv igjen.

Last ned heading.py fra Modellfiler nederst på siden og velg Åpne kode i Brick Studio.

EV3 er i baugen. Velg B, C og ↑− for hjulene slik at minus går fremover.

Hold båten tørr. Bruk et hardt, glatt gulv langt fra kanter. Legg en flat, sklisikker strimmel på 300 × 120 mm, høyst 1 mm tykk, under begge skovlhjulene.

Sett én rød fot på hvert hjul midt på strimmelen. Begge svarte sko skal gli på bart gulv. Ha en meter fri plass rundt.

Se fra gyrosensoren mot EV3. B er til venstre og C til høyre. La båten stå stille når du slår på og starter heading.py.

Merk av midten på drivakslingen på papir. Mål 200 mm rett frem. Merk av et nytt punkt 43 mm til høyre. Hold papiret unna glideskoene.

Se baugen dreie 12° med klokka og tilbake. Ved rødt lys sjekker du om føttene glipper, vinkelen driver eller kablene er byttet om.

Se hvor midtlinjen peker. Sikt først mot høyre merke og kom tilbake innen 12 mm fra det første. Grønt betyr at gyrosensoren bekreftet hver retning tre ganger innen 2°. Stopp med Tilbake hvis foten vipper eller underlaget flytter seg.

## Русский

Две команды выше работают без робота. Для настоящего поворота используйте файл Studio. Выставляйте красные опоры вручную при выключенном питании.

После запуска отойдите. Через секунду программа сделает 11 замеров за пять секунд. При разбросе больше 1° колёса останутся на месте. Перезапустите EV3, не двигая лодку, и повторите.

Скачайте heading.py в разделе «Файлы модели» внизу страницы и выберите «Открыть код» в Brick Studio.

Нос со стороны EV3. Для колёс выберите B, C и ↑−, чтобы минус означал движение вперёд.

Не мочите лодку. Выберите гладкий твёрдый пол вдали от краёв. Подложите под оба колеса нескользящую полоску 300 × 120 мм толщиной до 1 мм.

Поставьте по одной красной опоре каждого колеса на середину полоски. Обе чёрные накладки должны скользить по голому полу. Освободите метр со всех сторон.

Смотрите от гиродатчика к EV3. B слева, C справа. Не трогайте лодку при включении и запуске heading.py.

На бумаге отметьте середину ведущей оси. Отмерьте 200 мм прямо. Отметьте ещё одну точку на 43 мм правее. Бумага не должна попасть под полозья.

Нос должен повернуться на 12° по часовой стрелке и обратно. При красном свете проверьте сцепление опор, дрейф угла и подключение моторов.

Следите за направлением средней линии. Сначала цельтесь в правую метку, затем вернитесь в пределах 12 мм от первой. Зелёный свет означает, что гиродатчик трижды подтвердил каждое направление с точностью до 2°. Если опора качается или коврик съезжает, остановите кнопкой «Назад» и повторите установку.

## Deutsch

Die beiden Befehle oben laufen ohne Roboter. Nutze für die echte Drehung die Studio-Datei. Stelle die roten Füße bei ausgeschaltetem Gerät von Hand ein.

Halte nach dem Start Abstand. Nach einer Sekunde misst das Programm elfmal in fünf Sekunden. Liegen die Werte mehr als 1° auseinander, bleiben die Räder stehen. Starte den EV3 bei ruhendem Boot neu und versuche es wieder.

Lade heading.py unten auf der Seite unter Modelldateien herunter und wähle in Brick Studio „Code öffnen“.

Vorn ist der EV3. Wähle für die Räder B, C und ↑−, damit Minus vorwärts fährt.

Halte das Boot trocken. Wähle glatten, harten Boden fern von Kanten. Lege einen flachen Antirutschstreifen von 300 × 120 mm und höchstens 1 mm Dicke unter beide Schaufelräder.

Stelle je einen roten Fuß beider Räder mittig auf den Streifen. Beide schwarzen Schuhe müssen auf dem blanken Boden gleiten. Lass ringsum einen Meter frei.

Blicke vom Gyrosensor zum EV3. B liegt links und C rechts. Lass das Boot beim Einschalten und beim Start von heading.py ruhig stehen.

Markiere auf Papier die Mitte der Antriebsachse. Miss 200 mm geradeaus. Setze eine zweite Marke 43 mm rechts davon. Halte das Papier von den Gleitschuhen fern.

Der Bug dreht sich 12° im Uhrzeigersinn und zurück. Prüfe bei Rot, ob die Füße rutschen, der Winkel wandert oder die Kabel vertauscht sind.

Beobachte die Mittellinie. Sie soll erst zur rechten Marke und zum Schluss höchstens 12 mm neben die erste zeigen. Grün bedeutet, dass der Gyrosensor jede Richtung dreimal auf 2° genau bestätigt hat. Stoppe mit Zurück, falls ein Fuß kippt oder die Matte verrutscht.
