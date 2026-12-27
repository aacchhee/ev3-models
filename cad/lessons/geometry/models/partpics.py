"""Draw the small part pictures a building step shows beside its drawing.

Usage: python3 -B partpics.py FOLDER_WITH_LDRAW_ZIP OUT_FOLDER MODEL[:PART-COLOUR,...]...
Pictures that OUT_FOLDER already has stay as they are. Name a cable, which no model file holds, by itself: 11146-0.
"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image
from buildsteps import HERE, WHOLE, WITHIN, piece, rows

CREDIT = "Drawn by Brick Studio. Parts from LDraw.org, CC BY 2.0 and CC BY 4.0."
INNER = {"54715c01": "54725c01", "53793c00": "55968", "99550c01": "99617c01", "99535c01": "99543", "99385c01": "99386"}

# These are drawn from their front, where the button, the lens, the eyes or the charging socket are. From behind they all look alike.
FRONT = {"99385c01", "95648", "95650", "95652", "95654", "95656", "99380", "53793c00", "53793", "53792", "55969", "64892"}


def main():
    lib, out, *models = sys.argv[1:]
    out, wanted, credit = Path(out), {}, next(m for m in models if (HERE / m.partition(":")[0]).is_dir()).partition(":")[0]
    for name in models:
        name, _, only = name.partition(":")
        if not (HERE / name).is_dir():
            part, colour = name.split("-")
            if not (out / f"{name}.webp").exists(): wanted[name] = [[part, int(colour), [0, 0, 0], [1, 0, 0, 0, 1, 0, 0, 0, 1]]]
            continue
        parts = [piece(line) for line in rows(HERE / name / "model.ldr")]
        for part in parts:
            key = f"{WHOLE.get(part[0], part[0])}-{part[1]}"
            if part[0] in WITHIN or key in wanted or (out / f"{key}.webp").exists(): continue
            if only and key not in only.split(","): continue
            # A motor or sensor is drawn with the hub or button that belongs to it.
            near = [p for p in parts if p[0] == INNER.get(part[0])]
            near.sort(key=lambda p: sum((a-b)**2 for a, b in zip(p[2], part[2])))
            turn = lambda p: [p[0], p[1], [sum(part[3][3*k+i]*(p[2][k]-part[2][k]) for k in range(3)) for i in range(3)],
                              [sum(part[3][3*k+i]*p[3][3*k+j] for k in range(3)) for i in range(3) for j in range(3)]]
            wanted[key] = [turn(p) for p in [part, *near[:1]]]
    if not wanted: return print("nothing missing")
    sys.path.insert(0, str(HERE.parents[1]))
    import prepare
    prepare.BUILD = Path(lib).resolve()
    prepare.geometry({p[0] for v in wanted.values() for p in v}, prefix="partpics-")
    script = ("process.env.EV3_CAD_SOURCE=process.argv[1];const{render}=require(process.argv[2]);"
              "for(const [file,rows,eye] of JSON.parse(require('fs').readFileSync(0,'utf8'))) render(rows,eye,480,file,2)")
    subprocess.run(["node", "-e", script, str(prepare.BUILD / "partpics-cad.json"), str(HERE.parents[1] / "renderer.cjs")],
                   input=json.dumps([[str(out / f"{credit}-{k}.png"), v, [.68, -.6, -1] if k.rpartition("-")[0] in FRONT or v[0][0] in FRONT else [-.68, -.6, 1]] for k, v in wanted.items()]), text=True, check=True)
    for key in wanted:
        png = out / f"{credit}-{key}.png"  # the renderer wants a model name for its credit, the WebP gets its own
        seen = Image.open(png).convert("RGBA")
        flat = Image.new("RGBA", seen.size, "white")
        flat.alpha_composite(seen)
        flat = flat.convert("RGB")
        flat.thumbnail((240, 240), Image.LANCZOS)
        exif = Image.Exif()
        exif[33432] = CREDIT
        flat.save(out / f"{key}.webp", quality=90, exif=exif)
        png.unlink()
    print(len(wanted), "drawn:", *sorted(wanted))


if __name__ == "__main__":
    main()
