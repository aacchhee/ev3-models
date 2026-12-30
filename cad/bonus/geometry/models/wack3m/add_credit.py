"""Add the four source and adaptation notes after importing this guide."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
file = HERE.parents[4] / 'robots' / HERE.name / 'guide' / 'model.json'
guide = json.loads(file.read_text(encoding='utf8'))
guide['credit'] = [
    "© 2013 The LEGO Group. © 2013 Martyn Boogaarts. Redrawn by Brick Studio. Fit the bridge earlier. Delay the ball pin in the 3L beam to step 85. Plug in the infrared sensor before mounting it. Loop lead 1 forward under the touch sensor. The last steps show AA access. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 The LEGO Group. © 2013 Martyn Boogaarts. Tegnet på nytt av Brick Studio. Monter broen tidligere. Vent til trinn 85 med kulepinnen i 3L-bjelken. Koble til IR-sensoren før den monteres. Før ledning 1 frem i en løkke under trykksensoren. De siste trinnene viser tilgang til AA-batteriene. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 The LEGO Group. © 2013 Martyn Boogaarts. Новые рисунки Brick Studio. Перемычка ставится раньше, а штифт с шариком в балке 3L — на шаге 85. Подключите ИК-датчик до установки. Выведите провод 1 петлёй вперёд под датчиком касания. В конце показан доступ к батарейкам AA. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 The LEGO Group. © 2013 Martyn Boogaarts. Neu gezeichnet von Brick Studio. Baue die Brücke früher ein. Stecke den Kugelstift erst in Schritt 85 in den 3L-Träger. Schließe den Infrarotsensor vor der Montage an. Führe Kabel 1 in einer Schlaufe unter dem Berührungssensor nach vorn. Die letzten Schritte zeigen den Zugang zu den AA-Batterien. LDraw.org · CC BY 2.0 / 4.0."
]
guide['license'] = 'https://creativecommons.org/licenses/by-sa/4.0/'
file.write_text(json.dumps(guide, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
