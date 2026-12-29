"""Build EV3D4 reader assets and keep original attribution in every web image."""
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
plan = json.loads((HERE / "plan.json").read_text(encoding="utf8"))
subprocess.run([sys.executable, str(ROOT / "tools/import_lego.py"), str(HERE.parent),
                str(ROOT), str(ROOT / "build"), HERE.name], check=True)
folder = ROOT / "robots" / HERE.name / "guide"
path = folder / "model.json"
guide = json.loads(path.read_text(encoding="utf8"))
guide["credit"] = plan["reader"]["credit"]
guide["license"] = "https://creativecommons.org/licenses/by-sa/4.0/"
path.write_text(json.dumps(guide, ensure_ascii=False, indent=1)+"\n", encoding="utf8")

# Preserve the encoder's original pixels and compression. WebP stores EXIF
# in a separate, even-padded RIFF chunk. EXIF Copyright is ASCII.
notice = Image.Exif()
notice[0x8298] = ("EV3D4 (c) 2013 Vassilis Chryssanthakopoulos for LEGO. Original building instructions "
                  "by Philippe Hurbain. Brick Studio adaptation. Parts from LDraw.org, CC BY 2.0 and 4.0.")
block = notice.tobytes()
for image in folder.glob("*.webp"):
    data = bytearray(image.read_bytes())
    start = 12
    while data[start:start+4] != b"EXIF":
        if start >= len(data):
            raise ValueError(f"Missing EXIF in {image}")
        size = int.from_bytes(data[start+4:start+8], "little")
        start += 8 + size + size % 2
    size = int.from_bytes(data[start+4:start+8], "little")
    data[start+4:start+8+size+size%2] = len(block).to_bytes(4, "little") + block + bytes(len(block)%2)
    data[4:8] = (len(data)-8).to_bytes(4, "little")
    image.write_bytes(data)
