# Working on EV3 models

Generally choose efficient, pragmatic approaches over bombproof, overengineered ones.

Start with a small, dependable classroom set. Prioritise the Education Core Set 45544, its API, accurate drawings and clear instructions. Keep independent drawing review, software tests and actual build feedback separate. Never infer a successful physical test from a simulation.

## Read and maintain the model inventory

1. Before starting or resuming a model, fetch the latest development branch. Find its stable ID in [MODEL-INVENTORY.md](MODEL-INVENTORY.md) and compare the row with `robots/<id>/robot.json`, its profile and its guide. The mark and its reason come from [status.yml](studio/guides/status.yml). “Illustrated” in a robot record describes the available material. It does not certify a complete, audited or physically tested build.
2. Update the robot record as guide availability, API profiles or CAD paths change. Keep the profile and work-in-progress list in sync. Update the mark and reason only when the evidence changes. Keep each profile ID in exactly one status group. Keep drafts outside the catalogue.
3. The worker updates its own source files. The coordinator combines shared changes, runs `python -m studio.guides.catalogue` when profiles change, then `python tools/inventory.py` and `python tools/inventory.py --check`. Commit the generated inventory, source index and affected robot READMEs with the change. Never edit generated rows by hand.
4. Refresh and check the index on each target branch after combining concurrent work. Preserve other robots' changes. Record progress, blockers, review evidence and the next action in the assigned private work record during the task. Keep that material out of public files and commits.

## Preparation notes and sets

Follow [section 3 of the guide rules](BUILDING-GUIDE-RULES.md#3-sets-and-parts) for every version. Match the card, filter and overview. Every guide opens on [an overview](BUILDING-GUIDE-RULES.md#overview) with a large picture and three or four features of that robot, and step 1 is real building. A second brick always counts as another set, even for a controller. A few missing parts mean one set plus the exact extras. Name the sets that contain them and use neutral wording. Keep required quantities visible and group alternatives, optional parts and program requirements separately. Check the [reader data](studio/guides/lessons/README.md#preparation-notes) in all four languages. Make preparation part numbers open an offline picture card. Use clickable numbers only in the text, including extra motors and sensors. Keep pictures on the card. Give every identifiable optional part a card, including each optional device in the suggested ports for that version. Under **Found in** list all matching standard sets (Core 45544, Home 31313, Expansion 45560). Check alternate design numbers and preserve the builder’s place.

## Public references and guide footer

- Keep the guide static. On Build, keep **Ports** collapsed on all earlier steps, including cabling, and open it automatically on the final step. Allow manual toggling throughout. Use the [reader rule](BUILDING-GUIDE-RULES.md#reader-and-wiring) without per-step flags. Read connected devices and configure actual assignments only in the coding workspace.
- Link the design credit to the original source. Keep copyright, changes and applicable licences visible once. Omit internal names and file-format notes.
- An optional `youtube` entry in `robots/<id>/robot.json` is one verified public `https://www.youtube.com/watch?v=…` link to that design. Prefer the designer’s own video. Skip uncertain matches, distinct variants and duplicate video sources. Never embed the player or preload external media. Regenerate the catalogue and inventory as above.
- An optional `fitted` entry in `robots/<id>/robot.json` names the ports, such as `"A"`, whose device every drawn build has although programs can do without it. The guide then shows them without the word optional.

## Model lifecycle

- Keep only main and development long lived. Give each open design one permanent robots/<id> directory. Start new work with `git switch -c cad/<id> development`. Integrate the reviewed change into development and retire the temporary branch. Promote only reviewed files and required dependencies to main. Do not merge unrelated drafts.
- Put the profile, guide data and robot.json in the robot directory. Link to shared CAD family files from robot.json. Use the stable main directory for reports, including the step and variant when known. Draft links use development.
- A new catalogue card requires a working Python API and complete build steps. Existing API builds without steps of ours keep the white mark until their steps are drawn. Prioritise the core set before expanding that backlog.
- Keep our illustrated drafts without a dedicated API in work-in-progress.json. List each on the separate links page only. Keep proprietary entries exclusively in proprietary/links.json. Provide original source links only. Do not create branches, folders, guides or new implementations for them. Existing Python compatibility examples are separate from the catalogue.

## Completing a building guide

Read [BUILDING-GUIDE-RULES.md](BUILDING-GUIDE-RULES.md) in full before drawing, repairing or independently reviewing any guide or variant. It is the design and acceptance standard. Use [DRAWINGS.md](DRAWINGS.md) for permissions and credits. This checklist applies even when the assignment says only “complete illustrated guide”.

1. Trace every step to the original manual page or source geometry. Keep good original photos and pages. Build from loose parts through subassemblies, attachment, wiring and a final view. Show where each option branches and rejoins. Recheck numbering and cross-references after editing.
2. Let the picture explain the step. Use few parts and at most three short numbered actions, one per line. Split longer steps and draw each one. In our drawings, fill the frame, fade earlier parts and pull new parts out in full colour. In the main view outline only new white or light grey parts in thin dark grey. Use green insertion arrows. Match each visible receiving hole with a green circle or an aligned green cross. Show the connecting pins and axles. When insertion depth is hidden, keep the main view and add one small side cutaway showing the final depth. Check the exposed length against the CAD. If the socket or its orientation is still unclear, consider a top-down detail with a green cross on the socket. See [rules 2.8 and 2.9](BUILDING-GUIDE-RULES.md#2-drawings). Show right and wrong orientations side by side where needed.
3. Check counted parts boxes, generated length labels, kit totals and extra parts against the actual CAD and assembly. Check insertion order, collisions, support, movement and cable clearance. Run the [routine checks](tools/routine-check/README.md), [visibility checks](tools/hole-marks/README.md), LDraw checks and normal and optimised tests. Resolve findings before independent review. A skipped check is still open.
4. Inspect every rendered step, quantities, captions and credits in English, Norwegian Bokmål, Russian and German on phone and desktop. Have an independent reviewer reconstruct the build from the guide alone, count the parts, then compare to CAD, the original and the full design rules. Repair serious faults and have the changed steps checked once more. Minor errors go on the list, see [Releasing guides](#releasing-guides). Keep actual build feedback separate and check other guides using the same affected assembly.

## Releasing guides

- A guide update needs a short check only. The unit tests and the inventory check pass, the site builds, and every guide opens and pages through. See [Brick Studio](https://github.com/aacchhee/brickstudio/blob/main/AGENTS.md#checks-and-publishing). Its medium and full tests are for changes to the editor, the library and the apps. A guide update does not start them.
- Release robots as they get ready, several at a time. No robot waits for another.
- Only a serious fault holds a robot back, one that makes a child build something wrong, get stuck or be unsafe. It holds back that one robot, not its group.
- Minor errors do not hold back, restart or repeat anything. Put them on the list of small points for that robot. One sweep repairs them together.
- After a repair of a serious fault, check the changed steps once.

## Guide colours and versions

Apply section 4 of the guide rules per version. Green requires a successful physical build from our current steps, also for guides that follow the official manual. Yellow requires complete instructions with all automated checks and independent audits clear. Red is for steps that still need a check or a fix. White is for robots that people build from the original guide. Record the reason for the specific version. Never copy a build result from another version.

Show and open the highest-rated matching version on the family card. Keep the original order for ties. In Versions show each option’s colour, symbol and translated meaning. On cards show the mark alone. Ask for a report in every guide, at the last building step. Preserve an explicitly selected or linked version, including its wiring and report identity.

## Drawing revisions

Use the [LDraw and JSON step plan standard](STEP-PLANS.md) for new guides and when converting older ones. Store final placements and stable part IDs in LDraw. Keep the ordered actions, references, views, captions and stable step IDs in one editable plan. Build partial assemblies on demand. Prefer maintainable source files over persistent caches. Rebuild and compare all views before mixing a format conversion with a drawing revision. Record uncertain placements by ID for independent verification.

Keep the assembly, step order, part counts, translated text and camera choices as editable inputs. Keep shared drawing rules in the renderer. For every new or repaired guide, document the source paths, exact regeneration command, tool versions, output location and verification command with the model. Support selected steps and a full rebuild. See [regenerating pictures](cad/README.md#regenerating-pictures).

A drawing-only revision is a separate task. Regenerate in scratch space from a recorded baseline. Confirm that geometry, parts, order, wiring and content are unchanged. Check all affected guides when a shared style changes. Compare every changed image with its previous version, run the applicable scripts and get a fresh independent visual review before marking the revision checked. Keep the previous mechanical review and physical evidence attached to their original revision. A changed connection, sequence, cable route or instruction needs a new build review.

## Reproducible work

- Use robot and project names in communication, with stable IDs for paths. Check that a 12-year-old with the named set can build from the guide alone. Check left and right against the picture, gear travel, the floor plane, battery options, plugs, buttons and screen access. Distinguish a part that merely touches from a working connection.
- Follow [the CAD workflow](cad/README.md) and use [the verified LDraw archive](ldraw/README.md). Keep the library version and checksums with the build record. Never silently change parts libraries. Use [count_guide.py](tools/routine-check/count_guide.py) for kit checks. Inspect each warning against the actual geometry and record the evidence for any false alarm.
- Regenerate in a separate checkout with the [guide tools](tools/README.md). Check the set notes, filters, kinds, versions and projects in `studio/guides/lessons/`. Build the reader with `EV3_MODELS_SOURCE` pointing at the candidate. Verify the intended version via `?view=guides&robot=<profile-id>`, the report link, step navigation and long chapter lists.
- Keep a restorable private checkpoint after each milestone. Resume an existing task from the recorded revision and branch. Reconcile concurrent changes before integrating. Never share a repair checkpoint with an independent auditor.

## Hardware

Define all physical motor and sensor assignments together at the beginning of the program. Use names for roles and pass them through the configuration. Keep physical socket literals out of behaviour functions. Reject duplicate sockets, wrong port families and missing required devices. Test remapping, unplugged optional devices and both sensor and motor errors. A port scan identifies device types only. Leave wheel sides, direction and placement to the builder.

Keep internal reports, private source material, unpublished artwork and tooling conversations out of the public tree and history. Use Andrey Chesnokov <aacchhee@gmail.com> for commits with no co-author trailers.

## Licences

Keep original names for our own designs distinct from their inspirations. Preserve the credit “Model inspired by Fllcasts” where applicable. Use CC BY-SA 4.0 for our independently created drawings. Apply the source terms to adaptations, including CC BY-NC-SA 4.0 where required. Preserve design, source and LDraw credits. See DRAWINGS.md. Our original software uses GPL-3.0-or-later.

## Briefs for long assignments

Save the full text of a long assignment as `checkpoints/<task>/BRIEF.md` in the project's private GitHub repository. Start the work with a short prompt that names the repository and the brief. Read the brief in full first, keep `PROGRESS.md` beside it and resume from both. To change a running assignment, change the brief. Independent reviewers get a neutral brief of their own.

## Regular GitHub checkpoints

Every worker must push a recoverable checkpoint for each substantial task. Start with the base revision and scope. Push the first useful changes immediately, then at each milestone and **at least every 10 minutes while unsaved work accumulates**, whichever comes first. Push before long builds, renders, reviews, waits or handoffs and as soon as costly results arrive. Skip empty commits. Never wait for a shutdown request.

Save unfinished work in the project’s private GitHub repository. Include the base SHA, local commits or a complete patch, new files, essential inputs and findings, test status and the exact next action. Exclude secrets, caches and restricted sources. Use a separate path per task and worker. Verify that GitHub has the commit and that the files can be restored. The coordinator checks every active workspace. If a push fails, keep the local copy, report the gap and retry promptly without force-pushing. A checkpoint never authorises publication or deployment.

## Shutdown and resumption

On **shutdown soon** or **shutdown now**, immediately save and push work from every assigned cloud workspace and worktree to the project’s private GitHub repository. Include unfinished changes, new source files and a short recovery brief. Start the backup before waiting for any process. Never put private checkpoints in public history. Verify the remote commit. Do not start new work under either command.

- **Shutdown soon** allows running tasks, including long ones, about 20 minutes in total to finish. Save results as they arrive. Stop anything still running in time to save the final state.
- **Shutdown now** interrupts running work immediately. Do not wait for reviews, renders or tests. Preserve partial results and mark interrupted checks as unfinished.

For both commands, update the brief and push again for any changes since the first snapshot. Include the base revision, last completed step, open issues, evidence, interrupted work and exact next action. Report any unsynced files. On resumption read the latest private brief first and restore in an isolated checkout before continuing.

## Refresh the simulator when a model changes

The worker changing a drive, sensor, attachment, model file or port assignment
owns the update of `robots/<id>/simulation.yml` in the same change. Re-read the
current 3D assembly and wiring, regenerate the affected values, check the
front, gearing and left/right order and rerun a straight drive and a mirrored
turn. Keep estimates explicit. A new supported differential-drive model needs
a profile beside its guide. See [the profile format](SIMULATION.md).

After checking the values, run `python tools/simulation.py --reviewed <id>`
and commit the refreshed file. Run `python tools/simulation.py` to check the
whole set. The digest detects stale inputs. It cannot verify a measurement.
An independent reviewer compares the changed profile with the model before
promotion. Update Studio's model pin after the model changes are reviewed.
