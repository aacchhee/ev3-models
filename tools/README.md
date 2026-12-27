# Guide tools

For original and converted guides see [the step plan standard](../STEP-PLANS.md) and [the plan checker](../cad/step_plan.py).

Run the commands from the root of the models checkout. Use a separate working copy when importing or rendering, since the importers replace existing guide assets. Review the diff before merging.

- `prepare_drawings.py` creates the local part library folders. See the [drawing instructions](../cad/README.md).
- `routine-check/routine.py` checks geometry and build order. Supply the model, its reader data and the sets to check.
- `step-drawings` contains camera, step, tray and visibility tools. `hole-marks` contains the ring and length checks. `drawing` contains rendering examples.
- `import_ready.py READY . NUMBER...` takes folders named fll-NUMBER with reader.json, start.json, steps and front.png. It updates existing catalogue entries.
- `import_lego.py MODELS . PARTS ROBOT...` imports the selected model folders and their drawings. Use a folder of rendered loose parts for PARTS.
- `import_sugo.py` and `import_variants.py` expect prepared export folders under build. Run only when those inputs are complete.
- `check_guide.cjs` checks a built site in a browser. Set EV3_SITE to the Brick Studio checkout root and install Playwright and Chromium before use.
- `inventory.py` writes both indexes and the permanent robot directory pages. Pass `--check` to compare it with the saved version without writing changes.
