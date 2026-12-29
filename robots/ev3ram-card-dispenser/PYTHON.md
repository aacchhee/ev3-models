# Deal two cards

Open [deal.py](deal.py) in Brick Studio. Switch between Python and blocks to see the same program. In Simulate, select the EV3 Card Dispenser and press the centre button after starting. Leave the touch sensor released for two feeds or hold it during a turn to skip that feed. The display shows reflected light below the card.

For the model, check that the chute points straight ahead. Slide two flat cards in from the roller end with the long sides along the rails. Keep both loops outside the magazine and fingers clear of the rollers. The program records the starting position at the button press, turns to −8° and +8°, returns to centre and stops. It advances the rollers by 245° per feed. With both feeds enabled, the simulator ends at C = 0° and D = −490°. It does not model the cards.

| Name | Device | Port | Lead |
|---|---|---|---|
| BASE | Lower large motor for the chute | C | 25 cm |
| ROLLERS | Upper large motor for the feed | D | 50 cm |
| CARD | Colour sensor | 1 | 35 cm |
| SKIP | Touch sensor | 2 | 25 cm |

The four assignments are together at the top of the file. Keep the physical routing above with the specified leads. For a different setup in Python, change the constants and match the profile roles `base`, `rollers`, `card`, `skip`. The [robot class](../../builders.py) offers `feed_card()` and `deal_pair(spread=8)`. Its spread is limited to 1–8°.
