"""Draw the public plates of Seesaw and NXT Driving Base: earlier parts pale, new parts in colour with a violet outline.

Usage: python3 -B plates.py FOLDER_WITH_LDRAW_ZIP [NAME ...]
Writes to lessons/cad-tracked and names every new part that can hardly be seen.
"""
import json, subprocess, sys
from pathlib import Path
from render import HERE, stages

# model, rows already built, new rows, shift of the new rows, camera
PLATES = {
    "seesaw-linkage-p5": ("seesaw", (1, 46), (47, 58), 0, [1, -.45, .75]),
    # The gap between the two riders is drawn shorter than in the model.
    "seesaw-riders-p8": ("seesaw", (1, 74), (75, 148), -220, [.9, -.35, -.5]),
    # Page 24 of the author hides the new part. This is the right side, seen slightly from below.
    "nxt-driving-base-rollers-p24": ("nxt-driving-base", (1, 68), (69, 73), 0, [1, .3, -.7]),
}


def main():
    lib, *names = sys.argv[1:]
    cad = HERE.parents[1]
    jobs = []
    for name in names or PLATES:
        model, old, new, shift, eye = PLATES[name]
        rows = [r for _, group in stages(HERE / model / "model.ldr") for r in group]
        before = rows[old[0]-1:old[1]]
        after = [[r[0], r[1], [r[2][0], r[2][1], r[2][2]+shift], *r[3:]] for r in rows[new[0]-1:new[1]]]
        jobs.append((name, before, after, eye))
    sys.path.insert(0, str(cad))
    import prepare
    prepare.BUILD = Path(lib).resolve()
    prepare.geometry({r[0] for _, a, b, _ in jobs for r in a+b}, prefix="plates-")
    out = cad.parent / "lessons/cad-tracked"
    script = ("process.env.EV3_CAD_SOURCE=process.argv[1];const{render}=require(process.argv[2]);"
              "for(const [file,rows,eye,before] of JSON.parse(require('fs').readFileSync(0,'utf8')))"
              "console.log(JSON.stringify(render(rows,eye,1200,file,2,[0,-1,0],before,2)))")
    lines = subprocess.run(["node", "-e", script, str(prepare.BUILD / "plates-cad.json"), str(cad / "renderer.cjs")],
                           input=json.dumps([[str(out / f"{n}.png"), a+b, eye, len(a)] for n, a, b, eye in jobs]),
                           text=True, check=True, capture_output=True).stdout.splitlines()
    for (name, before, after, _), line in zip(jobs, lines, strict=True):
        seen = json.loads(line)[len(before):]
        print(name, len(after), "new, barely visible:", ", ".join(f"{r[0]} ({s} px)" for r, s in zip(after, seen) if s < 60) or "none")


if __name__ == "__main__":
    main()
