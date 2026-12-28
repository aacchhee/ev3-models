"""Reuse the reader's PNG credit fields on plates, covers and cable trays."""
from functools import cache
import json
from pathlib import Path
import subprocess

from PIL import PngImagePlugin

GUIDES = next(p for p in Path(__file__).resolve().parents if (p/'cad/step_plan.py').is_file())/'studio/guides'


@cache
def notice(name):
    code = "const a = require('./credits.cjs').texts(process.argv[1]); " \
           "console.log(JSON.stringify(a.map(x=>x.toString('latin1').split('\\0'))));"
    info = PngImagePlugin.PngInfo()
    for key, value in json.loads(subprocess.check_output(['node', '-e', code, name], cwd=GUIDES/'cad')):
        info.add_text(key, value)
    return info


def save(image, file):
    file.parent.mkdir(exist_ok=True, parents=True)
    metadata = notice('enterprise.png' if file.name.startswith('enterprise') else file.name)
    image.save(file, pnginfo=metadata)
