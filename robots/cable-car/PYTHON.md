# Cable Car

Under Model files select shuttle.py and Open code in Brick Studio. A drives the tyre. Touch 3 reverses the car and touch 1 ends the trip. Start midway after the adult checks. Centre starts on release. Centre also cancels. Back aborts through the EV3 runtime. Stop immediately for wrong direction, slip or rubbing.

Each leg starts once at 14% regulated speed with 25 ms waits, so A adds power on the climb to each end. A 300 ms window allows motor startup. Fewer than four degrees of progress stops the trip. Limits are 30 s per leg and 1500° out, 2700° back. Both contacts together, a wrong contact or a returning switch still pressed after 45° stop the drive. A timeout or lost grip can strand the car. Support it and reset by hand.
