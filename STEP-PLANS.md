# Editable robot instructions

Use **LDraw for placements and `plan.json` for the build**. Python reads them, checks the order, reconstructs a step and produces the reader data and drawings. Keep one editable plan for each distinct assembly. Make changes there, then regenerate. The [building guide rules](BUILDING-GUIDE-RULES.md) govern what the builder sees.

Use this format for every new guide we draw. Convert an existing guide when revising it. Keep sound original pages, photographs, terms and credits. A link to a third-party design does not need a plan. Some earlier JSON plans use LDraw row numbers and some earlier generators contain Python step lists. Migrate them in a separate change so a conversion can be checked independently of a drawing or engineering change.

## Find the source

Start at [the inventory](MODEL-INVENTORY.md) and follow the robot's CAD link. Store the plan beside its placements. See the [Simple SuGO Standard example](cad/variants/simple-sugo-standard). The original Simple SuGO is a separate guide.

| File | What to edit |
| --- | --- |
| `model.ldr` | Part type, colour, orientation and final position for each physical piece |
| Additional `.ldr` files | Parts specific to an optional assembly in the same coordinate system |
| `plan.json` | Step IDs, order, subassemblies, part references, camera choices, cable paths, detail views, captions and reader metadata |
| Python and shared drawing tools | Checks, placement calculations, projection and rendering rules used across steps |
| Reader data, numbered pictures and temporary LDraw views | Generated outputs. Replace only after comparison and review |

A drawing revision can be run a few times a year. Keep the inputs understandable. Reconstruct partial assemblies in memory on each run. Export a snapshot to a scratch folder for inspection when useful. Never maintain a second editable model per step.

## Identify individual pieces

A part number identifies a type of brick. A **part ID** identifies one physical instance. Two identical black pins have different IDs. Give each instance a positive integer, unique across the base and all its options. Put its ID directly before the type-1 placement.

```text
0 !BRICKSTUDIO ID 194
1 71 100 0 -280 1 0 0 0 0.8 0.6 0 -0.6 0.8 4519.dat
```

Here 194 is this axle, 4519 is the design and 71 is the colour. Move both lines together. An editor that strips the ID comments loses the mapping. Check a round trip before adopting a new editor. Allocate new IDs for new parts. Never recycle a retired ID, derive it from a line number or renumber surviving parts.

A **step ID** is a short descriptive name such as `flag-axle`. Its array position gives the displayed number. Reordering the array changes the number while the ID stays with the action. Record the robot, version, revision, step ID, displayed number and relevant part IDs when reporting a finding. Preserve earlier reports with their original revision.

## Describe a build

Give the plan a local `source` filename, optional `additionalSources`, and an ordered `steps` array. Use `reader` for titles, sets, credits and other reader metadata. Define cable paths once under `routes` and use their names in the steps. Describe the cover with `cover.refs` and `cover.eye`. Keep the licence and designer attribution with all outputs.

| Field | Meaning |
| --- | --- |
| `id`, `refs` | Stable step name and the parts taken from the tray for the first time. Use an empty list for a wiring or attachment step with no new parts. |
| `only` | Work on a loose module. Start with `[]`, then list its already built pieces. It stays separate until joined. |
| `join` | Previously built loose parts now moving into place. Do not count them in the tray again. |
| `draw`, `away` | Restrict the illustration to the listed parts, or omit earlier parts from the current view. Explain repeated builds and omissions. Never alter the inventory to simplify the picture. |
| `offsets` | For a partial insertion, pair each group of IDs with its actual translation from the finished position in LDraw units. Snapshots use these positions. Repeat or update the offsets in successive steps until seated. The next step starts at the preceding positions. Omit the group when it is fully seated. |
| `pull`, `fixed` | Each pull pairs a list of IDs with an exploded-view offset in LDraw units. A zero vector leaves the group in place. A stationary new part used as a support can be listed in `fixed`. |
| `eye`, `arrows`, `detail` | Camera direction, any explicit insertion arrows and a detail when needed. Use [rules 2.4–2.9](BUILDING-GUIDE-RULES.md#2-drawings) for the marks, depth and optional end view. |
| `text` | Four lists of short actions in English, Norwegian Bokmål, Russian and German, in that order. Keep each translation beside the same action. |
| `optional`, `routes`, `fixedRoutes`, `tags` | Reader option, named cables shown in this view, those of them to fade because they stay as they are, and labels. Check each option independently and in combination where supported. |

The named step is the point of reference for the entire revision. The array order supplies the current display number. Look up the ID in the plan to check what changes. Use the part IDs in the LDraw file to check where those pieces finish.

The plan describes actual pieces first. The renderer can show one of a mirrored pair, move a group temporarily or hide an obstruction. Those decisions never change the final placements. The [resolver](cad/step_plan.py) checks part IDs, loose assemblies, visible groups, pull vectors and translated action counts. The model's own geometry checks still need to confirm the physical fit.

### Rendering choices

Keep these optional settings in the plan. Reuse a shared renderer when adding another model.

- `sourceOrder` sorts previously placed parts by stable part ID for consistent overlap. `spread` separates mirrored groups along the horizontal axis for a drawing only.
- `halves` checks insertion arrows on the two sides separately. `whole` treats a previously built module as a unit. `alone` preserves the chosen camera for a drawing with a separately prepared detail. Inspect every fixed view manually.
- A `detail` has a `kind` and a camera. The current example supports a rim view, a correct and incorrect orientation comparison, and a motor cutaway. The cutaway refers to the installed motor, pins, beam and axle by ID and the internal drive hub by LDraw design. Its scale, offset and size control framing. Use the final placements for depth. Keep mechanical checks independent of which detail the illustrator chooses.
- Keep cable paths in `routes` as points in the assembly coordinate system. Reuse the same name in subsequent steps. Port tags identify the real plugs. Verify them against the model profile and the actual assembly.

For older plans without IDs, run the [existing family recipe](cad/README.md#regenerating-pictures) until the conversion is checked. Preserve the source placements, allocate IDs once and express all moved parts explicitly. Record a mapping from the old parts and step numbers. Compare old and new builds before changing any camera, part or caption.

## Example of a revision

In Simple SuGO Standard, `flag-arm` fits three pins (104, 105 and 131) and the bent beam (195) to the loose flag. To split that step, keep the pins in the first step. Add a step for the beam with a new ID. Include the three fitted pins in its `only` list and keep the pull for the beam. Move the actions in all four languages. The later `flag-axle` step installs axle 194 in the motor. The `mount-flag` step joins the complete flag.

To merge adjacent steps, retain the ID of the main action and record which earlier ID it absorbs. Combine the tray entries once, resolve any intervening joins and recheck the insertion order. Keep at most three short actions. The assembled part IDs and placements after the merged step must match the previous end state. Renumber generated output, update cross-references and verify all later steps.

## Check a change

Run from the root of the development checkout. The first two commands use only Python's standard library. The [variant recipe](https://github.com/aacchhee/ev3-models/blob/development/cad/variants/README.md) lists the drawing dependencies.

```sh
python cad/step_plan.py cad/variants/simple-sugo-standard
python cad/step_plan.py cad/variants/simple-sugo-standard --step flag-axle --output build/review/flag-axle.ldr
python cad/variants/generate.py simple-sugo-standard --check
python cad/variants/generate.py simple-sugo-standard --only flag-axle --output build/review
python cad/variants/generate.py simple-sugo-standard --images --output build/full
```

The exported snapshot shows the selected assembly after insertion, without the exploded offsets. Choose a new filename for each export. A step ID or number selects a drawing. During editing, generate into a fresh directory. Run `--check` against the saved reader after the reviewed output is in place. Verify geometry, trays, wiring, translations, credits and both phone and desktop views.

For a conversion, render every step and cover with the old and new plans using the same renderer, parts archive, fonts and environment. Compare each output and check final transforms, counts and translated text. Separately compare the new render with the last published pictures. Changes caused by a newer renderer need their own visual review. Keep a clear [revision record](AGENTS.md#drawing-revisions) and follow the [CAD workflow](cad/README.md).

## When sources are incomplete

Use the best permitted reference for each part and record where the evidence ends. Reconstruct one module at a time. In the private work record, link uncertain placements to the part ID, step ID, reference page or photograph and the check that could settle them. Keep guesses out of verified build claims. A clean rebuild cannot establish that a connection is strong, a shaft turns freely or a hand can insert the final pin. Obtain independent review and keep physical evidence separate.
