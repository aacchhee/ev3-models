# Deal two cards

[Set up the marked cards before loading · EN / NB / RU / DE](FEED.md)

Open [deal.py](deal.py) in Brick Studio. Switch between Python and blocks to see the same program. Choose EV3 Card Dispenser in Map ports. Before clicking Simulate, select the virtual centre button. Leave touch 2 released for two feeds, then try a second run with it pressed for none. The display shows reflected light below the card. The preview reads the inputs only at the start. To skip just the first feed on the real machine, hold touch 2 through the first turn and pause, then release as the chute turns back.

**NB** Velg midtknappen før du starter simuleringen. La trykksensor 2 være fri for to kort, eller velg «trykket inn» for ingen kort. Simulatoren leser verdiene bare ved start. På den ekte maskinen kan du hoppe over bare det første kortet. Hold trykksensor 2 inne gjennom den første dreiningen og pausen. Slipp når kortsjakten dreier tilbake.

**RU** Выберите центральную кнопку до запуска симуляции. Отпустите датчик касания 2 для выдачи двух карт или выберите нажатое состояние, чтобы пропустить обе. Симулятор считывает значения только при запуске. Чтобы пропустить только первую карту на настоящей машине, удерживайте датчик касания 2 во время первого поворота и паузы. Отпустите его, когда лоток начнёт поворачиваться обратно.

**DE** Wähle vor dem Start der Simulation die Mitteltaste. Bei freiem Berührungssensor 2 gibt die Maschine zwei Karten aus, bei gedrücktem keine. Der Simulator liest die Werte nur beim Start. Um an der echten Maschine nur die erste Karte auszulassen, halte Berührungssensor 2 während der ersten Drehung und Pause gedrückt. Lass ihn los, wenn die Rutsche zurückschwenkt.

For the model, check that the chute points straight ahead. Slide the rear edges under both panels as shown in FEED.md. Check the gate with one card before loading the second. Keep both loops outside the magazine and fingers clear of the rollers. The program records the starting position at the button press, turns to −8° and +8°, returns to centre and stops. It advances the rollers by 245° per feed. With both feeds enabled, the simulator ends at C = 0° and D = −490°. It does not model the cards.

| Name | Device | Port | Lead |
|---|---|---|---|
| BASE | Lower large motor for the chute | C | 25 cm |
| ROLLERS | Upper large motor for the feed | D | 50 cm |
| CARD | Colour sensor | 1 | 35 cm |
| SKIP | Touch sensor | 2 | 25 cm |

The four assignments are together at the start of the lesson function. Keep the physical routing above with the specified leads. For a different setup in Python, change the constants and match the profile roles `base`, `rollers`, `card`, `skip`. The [robot class](../../builders.py) offers `feed_card()` and `deal_pair(spread=8)`. Its spread is limited to 1–8°.
