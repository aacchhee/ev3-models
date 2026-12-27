# Working on EV3 models

Start with a small, dependable classroom set. Prioritise the Education Core Set 45544, its API, accurate drawings and clear instructions. Keep independent drawing review, software tests and actual build feedback separate. Never infer a successful physical test from a simulation.

## Model lifecycle

- Keep only main and development long lived. Give each open design one permanent robots/<id> directory. Start new work with `git switch -c cad/<id> development`. Integrate the reviewed change into development and retire the temporary branch. Promote only reviewed files and required dependencies to main. Do not merge unrelated drafts.
- Put the profile, guide data and robot.json in the robot directory. Link to shared CAD family files from robot.json. Use the stable main directory for reports, including the step and variant when known. Draft links use development.
- A new catalogue card requires a working Python API and complete build steps. Keep the existing API builds with incomplete instructions red until their steps are finished and checked. Prioritise the core set before expanding that backlog.
- Keep our illustrated drafts without a dedicated API in work-in-progress.json. List each on the separate links page only. Keep proprietary entries exclusively in proprietary/links.json. Provide original source links only. Do not create branches, folders, guides or new implementations for them. Existing Python compatibility examples are separate from the catalogue.
- Follow BUILDING-GUIDE-RULES.md. Preserve attribution and licence records. Regenerate the catalogue with `python -m studio.guides.catalogue`, then run `python tools/inventory.py`. Check both normal and optimised unit tests, LDraw references and the four-language reader.

## Hardware

Define all physical motor and sensor assignments together at the beginning of the program. Use names for roles and pass them through the configuration. Keep physical socket literals out of behaviour functions. Reject duplicate sockets, wrong port families and missing required devices. Test remapping, unplugged optional devices and both sensor and motor errors. A port scan identifies device types only. Leave wheel sides, direction and placement to the builder.

Keep internal reports, private source material, unpublished artwork and tooling conversations out of the public tree and history. Use Andrey Chesnokov <aacchhee@gmail.com> for commits with no co-author trailers.

## Licences

Use CC BY-SA 4.0 for our independently created drawings. Apply the source terms to adaptations, including CC BY-NC-SA 4.0 where required. Preserve design, source and LDraw credits. See DRAWINGS.md. Our original software uses GPL-3.0-or-later.
