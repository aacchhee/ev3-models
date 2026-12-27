# Rules for building guides

These rules apply to every guide and variant.

For the catalogue, pair a tested API with complete build instructions. Keep existing API entries with incomplete steps red. Our drafts awaiting an API have individual links under Work in progress. Proprietary references share one links page. See [the repository workflow](AGENTS.md).

## 1. Steps
1. Every robot has complete step-by-step instructions. We make them where they are missing.
2. Few parts per step.
3. Never a paragraph of instructions. Use numbered lines, or split the step in two or more.
4. About three short actions per step at most, one per line. A longer step is split, and each new step has its own drawing.
5. The drawing carries the step. The text only says what the drawing can't show, such as which way a pin faces.
6. Where the original author's manual exists, use it as the control: compare every step with its page.
7. Good and complete photos stay. Redraw only where photos are unclear or too few.

## 2. Drawings
1. Large, without empty margins. Wytch3's pages are the reference for size, LEGO's own manuals for style.
2. Parts already placed: pale.
3. New parts: full colour, pulled out from where they go.
4. Green arrows show where each new part goes in. The drawing alone must show exactly which hole each pin or part goes into. Every hole used in the step gets a green ring, and a script checks that each one can be seen. When a finished unit is mounted, the pins or axles that make the connection must be visible too. Where one is hidden, the view is turned or zoomed, a second view is added, or the step is split.
5. Outline only on new white and light grey parts: thin and dark grey. Never violet.
6. Every step has a parts box with counts. Longer parts also show their length there: straight beams from 5 holes in holes, axles from 3 studs in studs. Show it as in LEGO's parts overview for set 45544: only the number, blue in a small black square. The number comes from the part itself, by script (`ev3-tools/hole-marks/lengths.py`). It is a white square with a black outline and a blue number, below the count.
7. Where a part can go in wrongly (such as pins in a wheel rim), show the right and the wrong way side by side.

## 3. Sets and parts
1. Say which sets cover the build: core 45544, Home 31313, expansion 45560. Two core sets can often replace core + expansion.
2. Practical, not strict: colours and a pin or two don't matter.
3. Name only the one or two special parts, say which set has them, and offer a replacement for people with one set.
4. Where it can be computed, offer a rebuild with standard parts as a variant. The original stays.

## 4. Names and colour marks
1. Robots and their projects have names, not numbers, in all four languages (English, Norwegian, Russian, German).
2. Green: follows an author's guide completely, no errors found.
3. Yellow: seems OK, but is our own design.
4. Red: uncertain, or steps are missing. When unsure, use the more cautious colour.
5. A mark may turn green after someone has built the robot.
6. Credits, in all four languages:
   - Guides we redrew: the copyright line says "Redrawn by Brick Studio". The original designer, the link to the original and the LDraw credit stay beside it, for example "Original design by LEGO. Redrawn by Brick Studio, with parts from LDraw.org (CC BY 2.0 and 4.0)".
   - Robots of our own design: "Drawn by Brick Studio", with the LDraw credit. "Model inspired by Fllcasts" stays where it is used.
   - Photos and pages by the original authors: only the author's credit.

## 5. Checks before a guide counts as finished
1. Every guide we create gets an independent audit.
2. The auditor follows our steps and counts the parts. Parts boxes, total, 3D model and named sets must agree.
3. The auditor reports steps with too much in them.
4. Findings from real builds go back into the guide, and into other guides with the same parts.
5. Whatever a script can check is checked by script first, and its findings are repaired before an audit starts. The auditor looks at what a script can't judge: pictures, texts, movement, and the comparison with the manual.
