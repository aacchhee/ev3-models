# Drawing steps in the chosen style


- `renderer.cjs`: draws one picture. `render(parts, eye, size, file, 2, [0,-1,0], previous, {outline: true, arrows: [[from, to], ...], credits: () => []})`. `parts` are `[id, colour, position, matrix]`, the first `previous` ones are pale. Set `EV3_CAD_SOURCE` to the mesh file from `prepare.geometry(...)`.
- `geometry/pull.py`: pulls new parts back and finds the arrows by itself. `geometry/ARROWS.md` explains both.
- `sample/`: the script behind the sample pictures. `cd sample && mkdir -p out && python3 draw.py && node sheet.cjs` (three styles) or `node final.cjs` (chosen style). `parts.json` is BOBB3E, one row per part: number, step, id, colour, position, matrix. `sheet.cjs` and `final.cjs` hold the page with the step number, the counted parts box and the box for a unit built first.
