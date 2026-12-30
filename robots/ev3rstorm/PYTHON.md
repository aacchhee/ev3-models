# Drive with the remote

Open [remote.py](remote.py) in Brick Studio. Switch between Python and blocks to see the same program. Choose EV3RSTORM in Map ports.

On channel 1 the red buttons of the remote move the robot's left track and the blue ones the right track. On channel 2 the upper buttons turn the tool on the arm three turns one way and the lower buttons three turns the other way. The robot has to stand still for that. Point the launcher away from people and animals. The light is green on the way forward and red on the way back. Hold the touch sensor until the robot and the tool stop to end the program.

**NB** På kanal 1 styrer de røde knappene på fjernkontrollen robotens venstre belte og de blå det høyre. På kanal 2 dreier de øvre knappene verktøyet på armen tre omdreininger den ene veien og de nedre tre omdreininger den andre. Da må roboten stå stille. Pek kasteren bort fra mennesker og dyr. Lyset er grønt forover og rødt bakover. Hold trykksensoren inne til roboten og verktøyet stopper for å avslutte programmet.

**RU** На канале 1 красные кнопки пульта управляют левой гусеницей робота, синие правой. На канале 2 верхние кнопки поворачивают инструмент на руке на три оборота в одну сторону, нижние на три оборота в другую. При этом робот должен стоять. Не направляйте пусковую установку на людей и животных. При езде вперёд горит зелёный свет, назад красный. Чтобы завершить программу, удерживайте датчик касания, пока робот и инструмент не остановятся.

**DE** Auf Kanal 1 steuern die roten Tasten der Fernsteuerung die linke Kette des Roboters und die blauen die rechte. Auf Kanal 2 drehen die oberen Tasten das Werkzeug am Arm um drei Umdrehungen in die eine Richtung, die unteren um drei Umdrehungen in die andere. Dabei muss der Roboter stehen. Richte den Werfer nicht auf Menschen oder Tiere. Vorwärts leuchtet das Licht grün, rückwärts rot. Halte zum Beenden den Berührungssensor gedrückt, bis Roboter und Werkzeug stehen.

| Name | Device | Port |
|---|---|---|
| LEFT | Large motor, robot's left track | B |
| RIGHT | Large motor, robot's right track | C |
| ARM | Medium motor | A |
| STOP | Touch sensor | 1 |
| EYES | Infrared sensor | 4 |

The colour sensor on 3 is not used. The directions are calculated from the model. Nobody has tried the program on a real build yet.
