# Rules for building guides

Use the [step plan standard](STEP-PLANS.md) for the source of every new or converted guide. Split or merge steps in the plan. Keep surviving part and step IDs stable and regenerate the reader before checking the drawings.

Use this standard when writing, drawing and independently reviewing every guide and variant. The requirements for new drawings apply to our own artwork. Keep clear, complete and properly credited original pages and photos.

For the catalogue, pair a tested API with complete build instructions. Existing API entries without steps of ours stay in the catalogue with a white mark. Our drafts awaiting an API have individual links under Work in progress. Proprietary references share one links page. See [the repository workflow](AGENTS.md).

## 1. Steps
1. Every robot has complete step-by-step instructions. We make them where they are missing.
2. Few parts per step.
3. Never a paragraph of instructions. Use numbered lines, or split the step in two or more.
4. About three short actions per step at most, one per line. A longer step is split, and each new step has its own drawing.
5. The drawing carries the step. The text only says what the drawing can't show, such as which way a pin faces.
6. Where the original author's manual exists, use it as the control: compare every step with its page.
7. Good and complete photos stay. Redraw only where photos are unclear or too few.
8. **Say which side a part goes in from**, the same way as the arrow in the picture: “Push the pin in from inside, long end first.” Don't describe how it ends up, such as “long end outwards”. That reads as the opposite of the arrow.
9. **Say when something stays loose**, and which step locks it: “The wheel is still loose. Step 8 holds it.” Otherwise the builder looks for a mistake.
10. **Say when to put the battery in**, at the last step where the battery side is still open. Parts and cables must not cover it before that.

## 2. Drawings
1. Large, without empty margins. Wytch3's pages are the reference for size, LEGO's own manuals for style.
2. Parts already placed: pale.
3. New parts: full colour, pulled out from where they go.
4. Green arrows show insertion. Mark each visible receiving hole with its actual shape, even when every hole on the part is used. Use a green circle for a round hole and an aligned green cross for an axle socket. Show the connecting pins or axles when mounting a finished unit. Check visibility by script. Turn, enlarge or split the view if the builder could choose the wrong hole.
5. In the main view, use a thin dark grey outline only on new white and light grey parts. In a framed detail, a thin dark grey contour may separate an existing part from the section. Never use violet.
6. Give each drawn step a parts box with counts. Below each count, show the length of straight beams from 5 holes and axles from 3 studs. Use just the blue number in a white square with a black border as in the set 45544 parts overview. Generate lengths from LDraw with [the parts box helper](tools/hole-marks/lengths.py) for embedded boxes or [the reader generator](studio/guides/lengths.py) for web trays.
7. Where a part can go in wrongly (such as pins in a wheel rim), show the right and the wrong way side by side.
8. **Hidden insertion depth.** If the main picture cannot show how far a part goes in, keep that picture and add one small framed side cutaway. Cut along the insertion axis. Show the part in its final position, including where the tip stops and how much remains outside. Check the depth against the assembled model. Keep the detail free of extra arrows.

   For example, an axle passes through a round beam hole into a motor. Mark the beam hole with a green circle in the main picture. Show the axle seated in the hub in the cutaway. This is enough for a hidden socket with only one possible destination.

   The same rule covers a part that slides along an axle, such as a wheel rim, gear or bush. If nothing in the picture stops it, add the cutaway and say how much axle stays visible beyond it, counted in holes: “One hole of the axle still sticks out.” When a neighbouring part does stop it, name that part: “Push the bush up to the beam.” If in doubt whether the depth is clear, add the cutaway.
9. **Optional view from above.** When the builder could mistake the socket or its orientation, a small top-down view can show which one to use. Look straight into the opening and align a green cross with the arms of the actual axle socket. If the socket faces sideways, look along the axle instead. Keep the circle on the round opening in the main view. Omit the extra view when the main picture and cutaway already make the connection clear.
10. **EV3 and NXT leads.** Draw every lead as a flat cable with real EV3 plugs, never as a round cord or with round plugs. Show the keyed plug with its offset latch. Show which way the latch faces, where the plug seats and how the cable leaves it. On a straight lead the two latches sit on [opposite faces along the same edge](https://philohome.com/nxtcables/nxtcable.htm). Use a close-up if the socket is hidden. Colour traces may distinguish leads. Explain that the colours identify routes and label the ports so the builder can follow the wires without relying on colour.
    Fade the cables that are already plugged in, like earlier parts. When a view leaves some out, say so in the step or once in the overview. Give each cable of a robot its own colour, or draw them all black.
    Check the plug’s insertion path and room to release the latch. Check the cable’s width, thickness, bends, twist and slack through the permitted travel. Use the connector model’s cable exit as a reference and identify any estimated clearances. A simplified length symbol in the parts box is fine.

## 3. Sets and parts

### Overview

Every guide opens on **0 · Overview**, so the builder sees which robot this is and what it can do. A guide is not finished without it.

1. Show one large picture of the finished robot. Use the final view of the model, with all its cables, or a clear photo by the original author. Frame it without empty margins.
2. Everything about the whole robot belongs here: the short summary, difficulty, number of steps, sets, colour mark, extra parts and options. No step repeats it.
3. Under **What it can do**, name three or four features of exactly this robot. Say what it does and which part makes that possible, for example “One large motor lifts two forks to tip the opponent.” Leave out anything true of every EV3 robot. Use one short sentence each, for a reader aged 12, in all four languages.
4. Check each feature against the model, the ports and the guide. Say when a feature needs an optional part. Never promise movement that our program or model does not have.
5. **Step 1 is the first real building step.** It has no introduction, parts note or general advice.
6. Write the features in [overviews.yml](studio/guides/lessons/overviews.yml). The build fails when a green or yellow robot has none.

### Batteries

**The rechargeable battery is the default and six AA batteries are the backup.** Design every robot so that both fit. A robot that can't take the rechargeable battery needs a very strong argument, written down with the model. An original author's design that we show unchanged can be such a case.

1. The rechargeable battery is 18 LDU (about 7 mm) deeper than the AA lid. Keep the space under the lid free, or carry the EV3 on beams outside the deeper part. A cable may pass under the battery only where a gap stays free around it with the rechargeable battery in. It must never be pinched between the battery and another part.
2. The charging plug must reach the battery on the finished robot. The socket is in the middle below ports 1 to 4. Keep the way in front of it free, 30 mm long and 8 mm wide. A loose part that swings aside by hand may hang there.
3. The AA lid should open and the battery should come out without taking anything off. Keep the EV3 easy to lift out where that isn't possible.
4. Run `python tools/routine-check/battery.py cad/.../model.ldr` on the finished model. It checks the fit of both batteries, the charging plug and the way out.
5. Say in the overview which batteries fit, that the robot can be charged as it is, and what to do when AA batteries are empty.
6. When parts must come off to change AA batteries, add a last section **Change the batteries**. Take off as little as possible, in as few moves as possible, and keep the units together. Leave cables plugged in where they reach. Draw each move, then say that everything goes back in reverse order. Give the section exactly this heading, because it tells the reader not to count these steps as building steps.
7. The step that puts in the battery (section 1, rule 10) names the rechargeable battery first and AA batteries second.

### Base set and extra parts

1. Start with the smallest practical set for the selected version. Use **Base set** for one set and **Base sets** for several. For alternatives, ask the builder to choose one combination. When only specific devices are needed, start with **Motors and sensors**. Name the Core Set 45544, Home Set 31313 or Expansion Set 45560 by number. One short line is enough when the set covers the build.
2. **Count a second EV3 brick as another set**, even if it only runs a controller. The quadcopter uses four large motors and a separate controller brick, so it takes two Core Sets.
3. **A few extra parts count as one set plus those parts.** A second colour sensor means “Core Set 45544 + 1 colour sensor”. Both Core 45544 and Home 31313 contain one. State where a part can be found and leave the choice of borrowing or reusing it to the builder. Avoid shopping instructions.
4. Count the shortfall against the set inventory. Under each heading, give the count and part name directly, for example “1 large motor”. Say once that the listed parts are in addition to the base set. Label totals separately. Give useful part numbers, sizes and tested substitutes. Ignore colour differences and trivial pin substitutions when they do not affect the build. Flag calculated fits and substitutions that still need a physical check.
5. Put this note on the overview and keep it compact. Use the same order for every guide, with only the headings that apply. Start with the set, then **Motors and sensors**, **Frame**, **Wheels** and any special assembly, such as **Scoop and weights**. Keep one item or related pair per line. Separate required parts, optional accessories, alternative set combinations and equipment used only by a program. List shared extras once. Keep requirements visible and put secondary sourcing or fit details behind **Part details**.
6. Check the card, set filter, version selector and overview together in English, Norwegian Bokmål, Russian and German. A version with a required extra sensor belongs under its base set plus extras. A version without it can stay in the single-set filter. Use the [reader source notes](studio/guides/lessons/README.md#preparation-notes).
7. Offer a separate standard-parts variant when it can be verified. Keep the original guide available and describe the difference briefly.

### Part cards

- In preparation notes, make each part number open a small picture card in the guide. Set numbers stay plain text. Include the part number of an extra motor or sensor, such as a second colour sensor (95650). Use only the clickable number in the text. Keep the picture on the card, large enough to distinguish similar sensors by their faces. Keep quantities and the part name readable without opening anything.
- Give each identifiable optional part a card. Put the number beside the optional item where it is already listed. In the suggested port guide, include a clickable number for every optional motor or sensor on every version. Match the part shown in that build, including NXT hardware. Do not assign an EV3 device just because a port can accept it. Opening a card never selects the accessory or changes the program. Leave generic supplies such as paper as ordinary text.
- Show the part number, an accurate drawing, a short translated name and the square length label for measured axles and beams. Include the feature a builder can use to tell similar pieces apart, such as a stud or a round hole. Two numbers for the same part should open the same card.
- Under **Found in**, list **every standard EV3 set containing the part**, in this order when applicable. Use **Core 45544**, **Home 31313**, **Expansion 45560**. Include sets other than the one chosen for the build. An extra colour sensor belongs to both Core and Home. Check alternative design numbers and equivalent moulds against the set inventories. A colour change alone usually does not affect fit. If there is no confirmed match, omit this line.
- Opening or closing a card must preserve the guide, step, zoom and scroll position. Support touch, keyboard and offline reading. No separate catalogue is required. Check each translation and the smallest phone layout. See [the reader data instructions](studio/guides/lessons/README.md#part-cards).

### Reader and wiring

- A step shows the main picture first, then the close-ups, the parts box and last the words, on every device. The close-ups are more important than the text, so they and the parts must show without scrolling on a tablet or computer. Keep the words short enough for that: at most four short lines. Back and Next stay fixed at the bottom of the window, and the main picture keeps its size from step to step.
- Call close-ups by their number, never by “left” or “right”. They stand beside or below each other, depending on the screen.
- Keep navigation, zoom, projects and variants together. The model and version name shares one line with the section buttons, beside the status symbol, and may wrap there. It never takes a line of its own. On a phone the closed sections show only their numbers. Show preparation notes on the overview only. Check phone and tablet in both orientations, desktop, and guide zoom from 100% to 300%.
- On **Build**, put a compact **Ports** disclosure below the instructions whenever the version has port assignments. Start it **collapsed on every step except the final step**, including earlier cabling steps. Open it automatically on the final displayed step. Builders can open or close it at any time. Keep their choice when switching languages on the same step. Apply the default again when they move to another step. In the original page viewer use the final page. Keep **Projects** and **Versions** free of this row.
- Show the selected version’s suggested port roles and optional devices. The diagram is static. Keep model files and the compact feedback row below the guide. Omit internal IDs, lesson labels, file format notes and duplicate headings.
- When a step or a project asks the builder to start a program, name its file, say that it is under **Model files** at the bottom of the page and that **Open code** in Brick Studio opens it. Put the same instruction in the set-up lines of the Projects tab, in all four languages.
- Link the design credit to the original public source. Preserve the author, copyright, adaptation credit, changes and licence. Credit Brick Studio for a Core Set adaptation. Link a verified video externally, without embedding or preloading it. Distinguish a video of the original from instructions for a variant.
- Only the coding workspace reads or maps real devices. Opening a guide never tracks changes to a physical build or edits code. Keep optional devices unassigned until selected. **Run on robot** checks the devices used by the code against a fresh EV3 scan, even for a cached program. A mismatch must stop the run before transfer and offer reconnection or a code change. A scan cannot distinguish left from right among identical devices.

## 4. Names and colour marks
1. Robots and their projects have names, not numbers, in all four languages (English, Norwegian, Russian, German).
2. Every version has one mark. Each mark has its own symbol, and its meaning opens with a tap, so that nobody needs to see the colour:
   - **Green** ✓ · built with real bricks. Somebody built this version from our current steps and told us. This is the only way to green. A guide that follows LEGO's or the author's manual exactly, a clean audit, a simulation, a test of one motor or a build of another version is not enough. Record who built it, when, which version and options, and what they tried. A change to a part, its place or the order takes the green mark away. A renumbered step or a clearer picture or sentence does not.
   - **Yellow** ~ · checked, not built yet. The steps are drawn and complete. All automated checks and an independent audit of the current version have passed without open errors.
   - **Red** ? · not checked yet. The steps are there, but a check or a fix is still missing. The guide opens with one short warning.
   - **White** ↗ · original guide only. We have a program, and people build from LEGO's or the author's own guide, also when the reader shows the author's pages with our notes.
3. When in doubt use the lower mark. Correct and recheck the affected steps before raising it. A report from a user is a reason to ask and to check. Only we change a mark.
4. Every guide asks for a report at its last building step, a green one too. A real build can find faults that no check on a screen finds.
5. Rate each version separately in [status.yml](studio/guides/status.yml), including versions that share pictures. The catalogue shows and opens the best matching version in the order above. The Versions tab shows each version's own mark and text. Filters apply to one version at a time. Keep overviews of progress and evidence out of the website. A mark never waives the API, complete guide or review requirements for publication.
6. Credits, in all four languages:
   - Guides we redrew: the copyright line says "Redrawn by Brick Studio". The original designer, the link to the original and the LDraw credit stay beside it, for example "Original design by LEGO. Redrawn by Brick Studio, with parts from LDraw.org (CC BY 2.0 and 4.0)".
   - Robots of our own design: "Drawn by Brick Studio", with the LDraw credit. "Model inspired by Fllcasts" stays where it is used.
   - Every guide with our drawings also shows a separate line, "Guide redesign and drawings: Andrey Chesnokov". The reader adds it by itself. Never put this name beside the original designer's or in place of it.
   - Photos and pages by the original authors: only the author's credit.

## 5. Checks before a guide counts as finished
1. Every guide we create gets an independent audit. Scripted drawing revisions also require independent visual review of all changed views. Follow the [drawing revision workflow](AGENTS.md#drawing-revisions).
2. The auditor follows our steps and counts the parts. Parts boxes, total, 3D model and named sets must agree.
3. The auditor reports steps with too much in them.
4. Findings from real builds go back into the guide, and into other guides with the same parts.
5. Whatever a script can check is checked by script first, with [the routine check](tools/routine-check/README.md), and its findings are repaired before an audit starts. The auditor looks at what a script can't judge: pictures, texts, movement, and the comparison with the manual.
6. **Fitting check.** Test on the 3D model that every new part and every finished unit has a free way in, along the arrow in its picture and past everything already built. If it doesn't, change the order of the steps.
7. **No motor hangs on a single line of pins.** It would turn around them. Hold it at two places away from that line, or with a second beam. Check sensors, units and the EV3 the same way.
