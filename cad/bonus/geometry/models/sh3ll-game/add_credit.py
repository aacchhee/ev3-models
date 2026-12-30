"""Add the four source and adaptation notes after importing this guide."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
file = HERE.parents[4] / 'robots' / HERE.name / 'guide' / 'model.json'
guide = json.loads(file.read_text(encoding='utf8'))
guide['credit'] = [
    "© 2013 Ricardo Oliveira for The LEGO Group. Redrawn by Brick Studio. Revised gear and claw assembly, cup handles, EV3 tilt, wiring and battery access. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 Ricardo Oliveira for The LEGO Group. Tegnet på nytt av Brick Studio. Endret montering av tannhjul og klo, kopphåndtak, helning på EV3, kabling og tilgang til batteriet. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 Ricardo Oliveira для LEGO Group. Новые рисунки Brick Studio. Изменены сборка шестерён и захвата, ручки стаканчиков, наклон блока EV3, прокладка проводов и доступ к батарее. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 Ricardo Oliveira für die LEGO Gruppe. Neu gezeichnet von Brick Studio. Geänderte Montage von Zahnrädern und Greifer, Bechergriffe, Neigung des EV3, Kabelführung und Batteriezugang. LDraw.org · CC BY 2.0 / 4.0."
]
guide['license'] = 'https://creativecommons.org/licenses/by-sa/4.0/'
file.write_text(json.dumps(guide, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
