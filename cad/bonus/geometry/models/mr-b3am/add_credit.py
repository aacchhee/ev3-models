"""Add the four source and adaptation notes after importing this guide."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
file = HERE.parents[4] / 'robots' / HERE.name / 'guide' / 'model.json'
guide = json.loads(file.read_text(encoding='utf8'))
# The reader ends the line of the designer at the first full stop with a plain space. R. keeps a no-break space.
guide['credit'] = [
    "© 2013 Kenneth R. Madsen for The LEGO Group. Redrawn by Brick Studio. Added the half bush shown on page 53, fitted the panels earlier and split the guide insertion into stages. New checks, wiring and battery access. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 Kenneth R. Madsen for The LEGO Group. Tegnet på nytt av Brick Studio. La til den halve bøssingen fra side 53, monterte panelene tidligere og delte opp innsettingen av føringen. Nye kontroller, kabling og tilgang til batteriet. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 Kenneth R. Madsen для LEGO Group. Новые рисунки Brick Studio. Добавлена полувтулка со страницы 53, панели ставятся раньше, направляющая устанавливается поэтапно. Новые проверки, прокладка проводов и доступ к батарее. LDraw.org · CC BY 2.0 / 4.0.",
    "© 2013 Kenneth R. Madsen für die LEGO Gruppe. Neu gezeichnet von Brick Studio. Die Halbbuchse von Seite 53 ist ergänzt. Die Seitenwände werden früher montiert und die Führung schrittweise eingesetzt. Neue Kontrollen, Kabelführung und Batteriezugang. LDraw.org · CC BY 2.0 / 4.0."
]
guide['license'] = 'https://creativecommons.org/licenses/by-sa/4.0/'
file.write_text(json.dumps(guide, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
