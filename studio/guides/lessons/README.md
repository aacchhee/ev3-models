# Illustrated guides

For new or revised drawings, see [the step plan standard](../../../STEP-PLANS.md) and [guide rules](../../../BUILDING-GUIDE-RULES.md).

## Overview

Follow [the overview rules](../../../BUILDING-GUIDE-RULES.md#overview). Add three or four features for each profile to [overviews.yml](overviews.yml), one row per feature in English, Norwegian Bokmål, Russian and German. A version without rows of its own uses those of its robot. The picture is the catalogue picture, the summary comes from [projects.yml](projects.yml), and the difficulty and sets from their own files. A module shows its own cover when it has one. So does a version that shares the drawings of its robot, from `cad-covers/<version>.png`. A version with rows of its own takes its summary from `about` in [variants.yml](variants.yml).

## Preparation notes

Follow [Sets and parts](../../../BUILDING-GUIDE-RULES.md#3-sets-and-parts). Keep [needs.yml](needs.yml) and [sets.yml](sets.yml) together. Use a short translated row for a simple kit. Group longer notes by purpose, with one row per item in English, Norwegian Bokmål, Russian and German. The heading translations live in [labels.yml](../labels.yml). Start with `base` for one set or `sets` for several. If no set is specified, start with `devices`. Follow the SamBot order of `devices`, `frame`, `wheels` and special assemblies, skipping unused groups. Say once that the parts are additional. In the list write “1 large motor”. Use `choose` for alternative combinations and `details` for secondary information only. A version can override the shared guide note using its profile ID. A separate module with its own motors and sensors can have a note under `guide/module`, for example `quadcopter/controller`. The reader then hides **Ports**, which belong to the main build.

A missing motor, sensor, rim or axle is an extra part. Identify the part and its possible sources without telling people how to acquire it. Use `core-plus` or `home-plus` for a few extras. When the only extra is a colour sensor, use `core-colour` or `home-colour`. The filter groups these with extras and the card names the sensor. Use `more` when the robot needs NXT motors, which are in none of these sets. Count a second EV3 brick as another set, including a brick used in a controller. Test the version filters and language changes, then check that the note stands on the overview and on no step.

## Part cards

Follow [the part card rules](../../../BUILDING-GUIDE-RULES.md#part-cards). Put the number in each translation of the note. Add the picture stem and four short names to [parts.yml](parts.yml), using an existing picture in [own/parts](../own/parts) when possible. Keep equivalent numbers on the same card, for example 55981 and 20896. Record such entries in `partAliases` in [stage.cjs](../stage.cjs). Use clickable numbers only, including for sensors and motors. Pictures belong on the card. Check that the face of the sensor is visible there.

Cover every identifiable optional part. For optional port entries, [stage.cjs](../stage.cjs) finds the correct part number from the profile device and kit. The build fails if the reference is missing. Use the NXT motor for NXT builds even if the API calls it a large motor. Keep the suggested wiring unchanged. Check the cards with **Ports** open on the Build tab.

## Ports in the reader

Follow [Reader and wiring](../../../BUILDING-GUIDE-RULES.md#reader-and-wiring). Put a **Ports** row below the instructions on Build when the version has ports. Builders can expand or collapse it on any step. Start collapsed, even for wiring actions. Automatically expand only on the final displayed step or final page of an original manual. Use the reader’s navigation order, including substeps. No step annotations or caption matching are needed. A language change on the same step keeps the builder’s choice. Check direct jumps, Back, Next, the original page viewer and a return from Projects or Versions.

A guide built in parts, such as Robot Educator, lists what each part plugs in as `partPorts` in its `robots/<id>/robot.json`, with `base` for the main build. `partOptional` names the ports that part can do without. A part with no cable has an empty list and no **Ports** row.

The build checks that the references resolve, bundles the small pictures and looks up each part in the [standard set inventories](../../../tools/routine-check/sets.json) staged by Brick Studio. **Found in** lists every matching set, regardless of the current model. A part with two numbers, such as 32209 and 59426, belongs in `same` in that file. A set can contain a part without containing enough of it for the build. Check the bill of materials separately. Never infer absence from an incomplete inventory.

For a missing picture, use the [part renderer](../../../cad/lessons/geometry/models/partpics.py) with the project's LDraw library. Keep the credit metadata. To reproduce the yellow rear rim, run these commands from the model repository with the drawing environment active. The renderer needs a reference model for its temporary image credit. The final part carries its own credit.

```sh
mkdir -p build/parts
python3 -B cad/lessons/geometry/models/partpics.py build build/parts sambot:55981-14 55981-14
```

Inspect the rendered part and copy the approved picture to `studio/guides/own/parts/` before refreshing lengths with `python3 studio/guides/lengths.py ldraw/used-parts.zip`. In the reader, tap the number. Verify the picture, name, length and sets, close the card, then check that focus and the current step are preserved.

## Original sources

The original [Enterprise](https://ev3lessons.com/RobotDesigns/instructions/Enterprise.pdf)
and [Discovery](https://ev3lessons.com/RobotDesigns/instructions/discovery.pdf) manuals
and drawings are by Sanjay and Arvind Seshan, © 2020 [EV3Lessons](https://ev3lessons.com/en/RobotDesigns.html).
The manuals and our adaptations here (illustrations, selections, chapter headings and step
captions) are distributed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
Keep the credits, source links and licence with copies. These materials are separate from
the GPL code. No endorsement is implied.

The first two pages are WebP reproductions. For pages 3–8 we extracted the original
1701 × 2201 RGB images losslessly to PNG. Regions give left, top, right and bottom coordinates
on an 850 × 1100 reference grid. Each heading and step contains four Quarto
spans marked with the language codes `en`, `nb`, `ru` and `de`. Translations share
the same step number, page and image coordinates. The complete pages remain available alongside the steps.
Enterprise skips the printed number 18, so the rear view serves as a check with no new pieces.
Discovery divides the printed steps into smaller actions. See `printedStep` in the [step plan](../../../cad/lessons/geometry/models/discovery/plan.json) for the correspondence. The drive base follows printed steps 1–13. Range adds the ultrasonic unit from 17. Dual adds the colour mounts from 18 and 19. The tool, touch switch and gyro have separate chapters or steps.

Original PDF SHA-256 digests

- Enterprise `d8384c7cde030a6c0729cef77d08ccf19905d6fc6d8db0613214d3a58f8f573e`
- Discovery `27b0e02d257b1bc8404a372b82c719c358f040acd4a59dba3a6885f233398125`

## Redrawn views

The tracked chassis is adapted from [Philippe Hurbain’s TRACK3R](https://library.ldraw.org/omr/sets/1018). The 29 drawings in `cad-tracked/` retain [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) attribution. [The shared chapters](assemblies.yml) supply the same 23 steps to Wytch3 and TRACK3R. Each guide then continues with its own attachments. The Quarto build expands each `include` in place, assigns local numbers and copies each PNG once. When reusing a section, verify all pins, orientation and cable routing. Keep any differences outside the shared section.

The [CAD process](../cad/README.md) renders geometry from the authors' digital models and
the [LDraw.org parts library](https://library.ldraw.org/). New instructional drawings and
captions for the EV3Lessons models are shared under the same CC BY-NC-SA 4.0 as the manuals.
This covers all rendered PNGs in `cad/`, `cad-drive/`, `cad-nxt/`, `cad-sumo/`, `cad-steps/`, `cad-covers/`, `cad-parts/`, `cad-bases/` and `cad-animals/`. This includes parts, insets, digital build sequences and reconstructions based on photographs.
Each PNG carries its source, credit, change notice and [licence URL](https://creativecommons.org/licenses/by-nc-sa/4.0/) in text metadata. Keep these with copies and credit the original designers if your software strips the metadata.
The [LDraw library terms](https://library.ldraw.org/documentation/licenses-and-legal/legal-information) apply to the underlying parts.
The site includes rendered images, with no part meshes. LDraw part contributors used here include

Adriano Aicardi, Alex Taylor [anathema], Chris Dee [cwdee], Donald Sutter [technog], Evert-Jan Boer [ejboer], Franklin W. Cain [fwcain], Gerald Lasser [GeraldLasser], Guy Vivan [guyvivan], Ishino Keiichiro, J.C. Tchang [tchang], James Jessiman, Jeff Boen [onyx], Jens Brühl [jb70], Jeroen Ottens [JeroenOttens], Joerg Sommerer [Brickaneer], John Riley [jriley], Jonathan P. Brown, Kevin Clague [kclague], Lance Hopenwasser [cavehop], Lutz Uhlmann [El-Lutzo], Magnus Forsberg [MagFors], Marc Klein [marckl], Mark Kennedy [mkennedy], Massimo Maso [Sirio], Max Martin Richter [MMR1988], Max Murtazin [SwampKryakwa], Michael Heidemann [mikeheide], Niels Karsdorp [nielsk], Orion Pobursky [OrionP], Owen Burgoyne [C3POwen], Paul Easter [pneaster], Philippe Hurbain [Philo], Remco Braak [remco1974], Ross Crawford [rosco], Santeri Piippo [arezey], Steffen [Steffen], Steve Bliss [sbliss], Tim Gould [timgould], Tore Eriksson [Tore_Eriksson], Travis Cobbs [tcobbs], William Howard [WilliamH], Willy Tschager [Holly-Wood], [PTadmin].

See [EV3Lessons picture sources](ev3lessons/CREDITS.md) for the other illustrated guides. See the [profile index](../INVENTORY.md) for source links.
