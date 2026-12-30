"""Add the four source and adaptation notes after importing this guide."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
file = HERE.parents[4] / 'robots' / HERE.name / 'guide' / 'model.json'
guide = json.loads(file.read_text(encoding='utf8'))
guide['credit'] = [
    "© 2013 Lasse S.\u00a0Lauesen for The LEGO Group. Redrawn by Brick Studio. Rear legs use 3L studded axles instead of plain axles and half bushes. Revised assembly order, wiring and battery access. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 Lasse S.\u00a0Lauesen for The LEGO Group. Tegnet på nytt av Brick Studio. Bakbeina har 3L-aksler med knott i stedet for vanlige aksler og halve bøssinger. Endret rekkefølge, kabling og tilgang til batteriet. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 Lasse S.\u00a0Lauesen для LEGO Group. Новые рисунки Brick Studio. На задних ногах вместо обычных осей и полувтулок стоят оси 3L с выступом. Изменены порядок сборки, прокладка проводов и доступ к батарее. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 Lasse S.\u00a0Lauesen für die LEGO Gruppe. Neu gezeichnet von Brick Studio. Die Hinterbeine haben 3L-Achsen mit Noppe statt einfacher Achsen und Halbbuchsen. Geänderte Reihenfolge, Kabelführung und Batteriezugang. LDraw.org · CC BY 2.0 / 4.0."
]
guide['license'] = 'https://creativecommons.org/licenses/by-sa/4.0/'
file.write_text(json.dumps(guide, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
