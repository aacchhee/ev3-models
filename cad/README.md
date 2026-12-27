# Working on a robot

Start with [the step plan standard](../STEP-PLANS.md). LDraw holds part placements. The JSON plan controls assembly order and views. The [plan checker](step_plan.py) can export one partial assembly for inspection. Earlier generators below remain available during migration.

Find the robot in the [inventory](../MODEL-INVENTORY.md). The colour belongs to the published guide. A CAD draft can differ from that guide. Use only the design and source material credited with the selected model. The [building guide rules](../BUILDING-GUIDE-RULES.md) apply to every change.

1. Branch from development for active work, for example `git switch -c cad/rac3r development`.
2. Open the robot's permanent directory under [robots](../robots). Its robot.json points to the CAD family and model file. Put new guide data in the robot's guide directory.
3. Compare the parts, ports and set inventory. Check four languages and review the drawings. Have another builder follow the steps and count the pieces.
4. Update the manifest and run `python tools/inventory.py`. Integrate the work in development and retire the temporary branch. Promote just the approved model and dependencies to main. Keep unreviewed drafts out of releases.

## Check and draw

From the repository root, run the following offline checks. Python 3.10 or later is required. For drawing tools install NumPy, Pillow, PyYAML and Node.js 22. Some camera and geometry tools need Open3D. See the [variant instructions](https://github.com/aacchhee/ev3-models/blob/development/cad/variants/README.md) for tested versions.

```sh
python ldraw/check.py cad
python tools/inventory.py --check
node studio/guides/cad/inventory.cjs --check
python cad/bonus/geometry/models/verify_bonus.py
python tools/prepare_drawings.py
```

The final command creates separate working copies of the [LDraw parts](../ldraw/README.md) under the ignored build directory. Use `python tools/prepare_drawings.py --full` for a design that needs additional parts.

For example, to check the staged model and reader data for RAC3R, then regenerate the views in a scratch checkout, run

```sh
python cad/bonus/geometry/models/bonus.py rac3r --check
python cad/bonus/geometry/models/bonus.py rac3r --render build/lib
```

For the other families see the local source credits and generation scripts. The guides on the site live under [studio/guides](../studio/guides). Use the scripts in [tools](../tools) to import a checked guide, then build the reader in Brick Studio with this checkout as its model source. The original manuals and third-party images retain their own licences and author credits.

## Regenerating pictures

Keep a recipe beside each editable model. Document these inputs and outputs so the next contributor can reproduce the guide without a previous worker’s checkout.

| Record | What to keep |
|---|---|
| Source | Stable robot and variant IDs, geometry, part lists, step plan, captions, views and original credits |
| Environment | Pinned parts archive, generator, fonts and dependency versions |
| Commands | Full build, selected step or view, verification and import commands run from the repository root |
| Output | Stable filenames by step, generated cover, variants and extra views, and which reader data they replace |

Use a separate worktree because some generators also write assembly files. Run `python tools/prepare_drawings.py` before these examples. Only run the first example on models with a compatible `plan.json`. Use original author pages when they are already clear and complete.

```sh
python cad/lessons/geometry/models/buildsteps.py compact-bot --draw build/lib --only 3,7-9
python cad/bonus/geometry/models/bonus.py rac3r 07 --render build/lib --draft build/preview
```

For the set variants, including Simple SuGO Standard, use the [development generator](https://github.com/aacchhee/ev3-models/blob/development/cad/variants/README.md#selected-steps). A change to a shared renderer can affect many guides. Identify all consumers before choosing the pages to rerender. Check each affected step and secondary view, compare the assembly and parts totals, inspect the multilingual reader and request an independent review of the changed illustrations. Do not publish scratch output or mark a visual check complete solely because rendering succeeded.
