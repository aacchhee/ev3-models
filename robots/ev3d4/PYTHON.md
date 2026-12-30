# Drive with the remote

Open [remote.py](remote.py) in Brick Studio. Switch between Python and blocks to see the same program. Choose EV3D4 in Map ports.

On channel 1 the red buttons of the remote move the robot's left wheel and the blue ones the right wheel. The upper buttons drive forward, with the display in front. The large button at the top turns the light orange until you press it again. The light is green on the way forward and red on the way back. The touch sensor in the head ends the program. The head stays still.

**NB** På kanal 1 styrer de røde knappene på fjernkontrollen robotens venstre hjul og de blå det høyre. De øvre knappene kjører forover, med skjermen foran. Den store knappen øverst gjør lyset oransje til du trykker på den igjen. Lyset er grønt forover og rødt bakover. Trykksensoren i hodet avslutter programmet. Hodet står stille.

**RU** На канале 1 красные кнопки пульта управляют левым колесом робота, синие правым. Верхние кнопки ведут робота вперёд, экраном вперёд. Большая кнопка сверху включает оранжевый свет, пока вы не нажмёте её ещё раз. При езде вперёд горит зелёный свет, назад красный. Датчик касания в голове завершает программу. Голова не поворачивается.

**DE** Auf Kanal 1 steuern die roten Tasten der Fernsteuerung das linke Rad des Roboters und die blauen das rechte. Die oberen Tasten fahren vorwärts, mit dem Display vorn. Die große Taste oben schaltet das Licht auf Orange, bis du sie noch einmal drückst. Vorwärts leuchtet das Licht grün, rückwärts rot. Der Berührungssensor im Kopf beendet das Programm. Der Kopf bewegt sich nicht.

| Name | Device | Port |
|---|---|---|
| LEFT | Large motor, robot's left wheel | C |
| RIGHT | Large motor, robot's right wheel | B |
| STOP | Touch sensor | 1 |
| EYES | Infrared sensor | 4 |

The medium motor on A and the colour sensor on 3 are not used. The directions are calculated from the model. Nobody has tried the program on a real build yet.
