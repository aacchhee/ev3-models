# Drive with the remote

Open [remote.py](remote.py) in Brick Studio. Switch between Python and blocks to see the same program. Choose GRIPP3R in Map ports.

Before you start, switch off the EV3. Set a gap of 48 mm between the rollers and let the red button spring out. On channel 1 the red buttons of the remote move the left track and the blue ones the right track. The upper buttons drive the claw first. On channel 4 hold the upper red button to close the claw and the lower red button to open it. Let go as soon as the rollers hold the load, or when the claw is open far enough. When the load presses the touch sensor, the robot stops and closes the claw a little. Let go of the drive buttons, then press them again to drive on. Close the claw further with the remote if needed. The centre button of the EV3 ends the program.

**NB** Slå av EV3 før du starter. Still inn 48 mm mellom rullene, og la den røde knappen sprette ut. På kanal 1 beveger de røde knappene på fjernkontrollen venstre belte og de blå høyre belte. De øvre knappene kjører med kloa først. På kanal 4 holder du inne den øvre røde knappen for å lukke kloa og den nedre røde for å åpne den. Slipp så snart rullene holder lasten, eller når kloa er åpen nok. Når lasten trykker på trykksensoren, stopper roboten og lukker kloa litt. Slipp kjøreknappene og trykk på nytt for å kjøre videre. Lukk kloa mer med fjernkontrollen om nødvendig. Midtknappen på EV3 avslutter programmet.

**RU** Перед запуском выключите EV3. Оставьте между роликами 48 мм и проверьте, что красная кнопка отжата. На канале 1 красные кнопки пульта двигают левую гусеницу, синие правую. Верхние кнопки ведут робота захватом вперёд. На канале 4 удерживайте верхнюю красную кнопку, чтобы закрыть захват, и нижнюю красную, чтобы открыть. Отпустите кнопку, как только ролики удержат груз или захват откроется достаточно широко. Когда груз нажимает на датчик касания, робот останавливается и немного закрывает захват. Чтобы ехать дальше, отпустите кнопки движения и нажмите их снова. Если нужно, закройте захват сильнее с пульта. Средняя кнопка EV3 завершает программу.

**DE** Schalte den EV3 vor dem Start aus. Stelle 48 mm Abstand zwischen den Rollen ein und lass den roten Knopf herausspringen. Auf Kanal 1 bewegen die roten Tasten der Fernsteuerung die linke Kette und die blauen die rechte. Die oberen Tasten fahren mit der Klaue voran. Halte auf Kanal 4 die obere rote Taste, um die Klaue zu schließen, und die untere rote, um sie zu öffnen. Lass los, sobald die Rollen die Last halten oder die Klaue weit genug offen ist. Drückt die Last auf den Berührungssensor, hält der Roboter an und schließt die Klaue ein wenig. Lass die Fahrtasten los und drücke sie erneut, um weiterzufahren. Schließe die Klaue bei Bedarf mit der Fernsteuerung weiter. Die Mitteltaste des EV3 beendet das Programm.

| Name | Device | Port |
|---|---|---|
| LEFT | Large motor, left track | B |
| RIGHT | Large motor, right track | C |
| CLAW | Medium motor, claw | A |
| TOUCH | Touch sensor | 1 |
| EYES | Infrared sensor | 4 |

A plus speed on A closes the claw. The directions are calculated from the model. Nobody has tried the program on a real build yet.
