# Walk with the remote

Open [remote.py](remote.py) in Brick Studio. Switch between Python and blocks to see the same program. Choose DINOR3X in Map ports.

Before you start, switch off the EV3 and set the two outer cranks so that they point in opposite directions. Close the jaw. On channel 1 the red buttons of the remote move the left legs and the blue ones the right legs. The upper buttons walk toward the head. After a turn the legs may no longer take turns, so set the cranks again. The beacon button opens the jaw. Press it again to close the jaw. The centre button of the EV3 ends the program. The touch sensor under the robot is not a stop button.

**NB** Slå av EV3 før du starter, og still de to ytre sveivene slik at de peker hver sin vei. Lukk kjeven. På kanal 1 beveger de røde knappene på fjernkontrollen beina til venstre og de blå beina til høyre. De øvre knappene går mot hodet. Etter en sving kan det hende at beina ikke lenger går etter tur. Still da sveivene på nytt. Den store knappen øverst åpner kjeven. Trykk på den igjen for å lukke. Midtknappen på EV3 avslutter programmet. Trykksensoren under roboten er ikke en stoppknapp.

**RU** Перед запуском выключите EV3 и поставьте два наружных кривошипа в противоположные стороны. Закройте пасть. На канале 1 красные кнопки пульта двигают левые ноги, синие правые. Верхние кнопки ведут в сторону головы. После поворота ноги могут перестать шагать по очереди, тогда снова выставьте кривошипы. Большая кнопка сверху открывает пасть. Нажмите её ещё раз, чтобы закрыть. Средняя кнопка EV3 завершает программу. Датчик касания под роботом не служит кнопкой остановки.

**DE** Schalte den EV3 vor dem Start aus und stelle die zwei äußeren Kurbeln so, dass sie in entgegengesetzte Richtungen zeigen. Schließe den Kiefer. Auf Kanal 1 bewegen die roten Tasten der Fernsteuerung die linken Beine und die blauen die rechten. Die oberen Tasten laufen zum Kopf hin. Nach einer Kurve bewegen sich die Beine vielleicht nicht mehr abwechselnd. Stelle dann die Kurbeln neu. Die große Taste oben öffnet den Kiefer. Drücke sie noch einmal, um ihn zu schließen. Die Mitteltaste des EV3 beendet das Programm. Der Berührungssensor unter dem Roboter ist keine Stopptaste.

| Name | Device | Port |
|---|---|---|
| LEFT | Large motor, left legs | B |
| RIGHT | Large motor, right legs | C |
| JAW | Medium motor, jaw | A |
| EYES | Infrared sensor | 4 |

The touch sensor on 1 is not used. The directions are calculated from the model. Nobody has tried the program on a real build yet.
