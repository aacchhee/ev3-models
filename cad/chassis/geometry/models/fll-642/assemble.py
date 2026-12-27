"""Twin Trail, a track vehicle with skis of our own. 20 LDU per hole, +Z to the skis and +Y down."""
import json
from math import cos, radians, sin
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ownguide import build, parts, step

# number part colour x y z rotation, in the order of the steps
PARTS = parts("""
1 95658 15 0 0 0 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
2 3708 0 0 0 0 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
3 3708 0 0 16.733768061 -179.220481549 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
4 2780 0 -30 13.015152936 -139.393707871 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
5 2780 0 30 13.015152936 -139.393707871 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
6 32525 71 -40 7.437230249 -79.653547355 0 1 0 -0.995669342 0 -0.092965378 -0.092965378 0 0.995669342
7 32525 71 40 7.437230249 -79.653547355 0 1 0 -0.995669342 0 -0.092965378 -0.092965378 0 0.995669342
8 6558 1 0 -52.302930267 -85.231470042 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
9 6558 1 0 -56.021545391 -45.404696364 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
10 32278 15 -20 -65.318083203 54.162237829 0 1 0 -0.995669342 0 -0.092965378 -0.092965378 0 0.995669342
11 32278 15 20 -65.318083203 54.162237829 0 1 0 -0.995669342 0 -0.092965378 -0.092965378 0 0.995669342
12 2780 0 -30 -57.880852954 -25.491309526 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
13 2780 0 -30 -67.177390766 74.075624668 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
14 2780 0 30 -57.880852954 -25.491309526 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
15 2780 0 30 -67.177390766 74.075624668 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
16 32523 4 -40 -77.794239793 -27.350617088 0 1 0 -0.092965378 0 0.995669342 0.995669342 0 0.092965378
17 32523 4 40 -77.794239793 -27.350617088 0 1 0 -0.092965378 0 0.995669342 0.995669342 0 0.092965378
18 32526 15 -40 -99.566934194 -9.296537812 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
19 32526 15 40 -99.566934194 -9.296537812 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
20 2780 0 -50 -97.707626631 -29.20992465 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
21 2780 0 -50 -101.426241756 10.616849027 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
22 2780 0 -50 -105.144856881 50.443622704 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
23 2780 0 -50 -107.004164443 70.357009543 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
24 2780 0 50 -97.707626631 -29.20992465 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
25 2780 0 50 -101.426241756 10.616849027 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
26 2780 0 50 -105.144856881 50.443622704 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
27 2780 0 50 -107.004164443 70.357009543 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
28 32278 15 -60 -95.848319069 -49.123311489 0 1 0 -0.995669342 0 -0.092965378 -0.092965378 0 0.995669342
29 32278 15 60 -95.848319069 -49.123311489 0 1 0 -0.995669342 0 -0.092965378 -0.092965378 0 0.995669342
30 32525 71 0 -102.746552971 -190.376326923 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
31 2780 0 -80 -92.789859552 -189.446673141 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
32 2780 0 80 -92.789859552 -189.446673141 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
33 6536 71 -80 -84.692473695 -168.603632521 1 0 0 0 0.092965378 0.995669342 0 -0.995669342 0.092965378
34 6536 71 80 -84.692473695 -168.603632521 1 0 0 0 0.092965378 0.995669342 0 -0.995669342 0.092965378
35 2780 0 -40 -112.703246391 -191.305980704 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
36 2780 0 40 -112.703246391 -191.305980704 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
37 32525 71 0 -125.058243719 48.584315142 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
38 2780 0 -80 -115.1015503 49.513968923 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
39 2780 0 80 -115.1015503 49.513968923 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
40 6536 71 -80 -103.285549318 30.530235866 1 0 0 0 -0.092965378 -0.995669342 0 0.995669342 -0.092965378
41 6536 71 80 -103.285549318 30.530235866 1 0 0 0 -0.092965378 -0.995669342 0 0.995669342 -0.092965378
42 2780 0 -40 -135.014937139 47.654661361 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
43 2780 0 40 -135.014937139 47.654661361 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
44 32062 4 -70 -84.692473695 -168.603632521 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
45 32062 4 -70 -103.285549318 30.530235866 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
46 32062 4 70 -84.692473695 -168.603632521 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
47 32062 4 70 -103.285549318 30.530235866 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
48 3713 71 -60 16.733768061 -179.220481549 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
49 3713 71 -80 16.733768061 -179.220481549 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
50 3713 71 -60 0 0 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
51 3713 71 -80 0 0 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
52 3713 71 60 16.733768061 -179.220481549 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
53 3713 71 80 16.733768061 -179.220481549 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
54 3713 71 60 0 0 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
55 3713 71 80 0 0 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
56 57519 0 -100 0 0 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
57 57519 0 -100 16.733768061 -179.220481549 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
58 57518 0 -100 -31.597037043 -183.733115796 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
59 57518 0 -100 -34.385998387 -153.863035538 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
60 57518 0 -100 -37.17495973 -123.992955279 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
61 57518 0 -100 -39.963921074 -94.122875021 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
62 57518 0 -100 -42.752882417 -64.252794763 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
63 57518 0 -100 -45.541843761 -34.382714505 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
64 57518 0 -100 -48.330805104 -4.512634247 -1 0 0 0 0.975665697 -0.219263419 0 -0.219263419 -0.975665697
65 57518 0 -100 -41.752902541 24.757336676 -1 0 0 0 0.660450326 -0.75086974 0 -0.75086974 -0.660450326
66 57518 0 -100 -19.226810335 44.57084646 -1 0 0 0 0.092965378 -0.995669342 0 -0.995669342 -0.092965378
67 57518 0 -100 10.643269923 47.359807804 -1 0 0 0 -0.510029185 -0.860157097 0 -0.860157097 0.510029185
68 57518 0 -100 36.447982822 32.058932267 -1 0 0 0 -0.918209934 -0.396094076 0 -0.396094076 0.918209934
69 57518 0 -100 48.330805104 4.512634247 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
70 57518 0 -100 51.119766448 -25.357446011 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
71 57518 0 -100 53.908727791 -55.227526269 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
72 57518 0 -100 56.697689135 -85.097606527 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
73 57518 0 -100 59.486650478 -114.967686785 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
74 57518 0 -100 62.275611822 -144.837767043 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
75 57518 0 -100 65.064573165 -174.707847301 -1 0 0 0 -0.975665697 0.219263419 0 0.219263419 0.975665697
76 57518 0 -100 58.486670602 -203.977818225 -1 0 0 0 -0.660450326 0.75086974 0 0.75086974 0.660450326
77 57518 0 -100 35.960578396 -223.791328009 -1 0 0 0 -0.092965378 0.995669342 0 0.995669342 0.092965378
78 57518 0 -100 6.090498138 -226.580289352 -1 0 0 0 0.510029185 0.860157097 0 0.860157097 -0.510029185
79 57518 0 -100 -19.714214761 -211.279413816 -1 0 0 0 0.918209934 0.396094076 0 0.396094076 -0.918209934
80 57519 0 100 0 0 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
81 57519 0 100 16.733768061 -179.220481549 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
82 57518 0 100 -31.597037043 -183.733115796 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
83 57518 0 100 -34.385998387 -153.863035538 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
84 57518 0 100 -37.17495973 -123.992955279 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
85 57518 0 100 -39.963921074 -94.122875021 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
86 57518 0 100 -42.752882417 -64.252794763 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
87 57518 0 100 -45.541843761 -34.382714505 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
88 57518 0 100 -48.330805104 -4.512634247 -1 0 0 0 0.975665697 -0.219263419 0 -0.219263419 -0.975665697
89 57518 0 100 -41.752902541 24.757336676 -1 0 0 0 0.660450326 -0.75086974 0 -0.75086974 -0.660450326
90 57518 0 100 -19.226810335 44.57084646 -1 0 0 0 0.092965378 -0.995669342 0 -0.995669342 -0.092965378
91 57518 0 100 10.643269923 47.359807804 -1 0 0 0 -0.510029185 -0.860157097 0 -0.860157097 0.510029185
92 57518 0 100 36.447982822 32.058932267 -1 0 0 0 -0.918209934 -0.396094076 0 -0.396094076 0.918209934
93 57518 0 100 48.330805104 4.512634247 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
94 57518 0 100 51.119766448 -25.357446011 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
95 57518 0 100 53.908727791 -55.227526269 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
96 57518 0 100 56.697689135 -85.097606527 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
97 57518 0 100 59.486650478 -114.967686785 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
98 57518 0 100 62.275611822 -144.837767043 -1 0 0 0 -0.995669342 -0.092965378 0 -0.092965378 0.995669342
99 57518 0 100 65.064573165 -174.707847301 -1 0 0 0 -0.975665697 0.219263419 0 0.219263419 0.975665697
100 57518 0 100 58.486670602 -203.977818225 -1 0 0 0 -0.660450326 0.75086974 0 0.75086974 0.660450326
101 57518 0 100 35.960578396 -223.791328009 -1 0 0 0 -0.092965378 0.995669342 0 0.995669342 0.092965378
102 57518 0 100 6.090498138 -226.580289352 -1 0 0 0 0.510029185 0.860157097 0 0.860157097 -0.510029185
103 57518 0 100 -19.714214761 -211.279413816 -1 0 0 0 0.918209934 0.396094076 0 0.396094076 -0.918209934
104 32123a 14 -115 0 0 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
105 32123a 14 -115 16.733768061 -179.220481549 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
106 32123a 14 115 0 0 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
107 32123a 14 115 16.733768061 -179.220481549 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
108 2780 0 -30 -74.614621015 153.729172023 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
109 2780 0 -30 -78.33323614 193.5559457 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
110 2780 0 30 -74.614621015 153.729172023 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
111 2780 0 30 -78.33323614 193.5559457 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
112 40490 71 -40 -82.051851264 233.382719378 0 1 0 -0.995669342 0 -0.092965378 -0.092965378 0 0.995669342
113 40490 71 40 -82.051851264 233.382719378 0 1 0 -0.995669342 0 -0.092965378 -0.092965378 0 0.995669342
114 32524 71 0 -67.716387113 294.982187456 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
115 2780 0 -60 -77.673080532 294.052533675 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
116 2780 0 60 -77.673080532 294.052533675 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
117 2780 0 -20 -77.673080532 294.052533675 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
118 2780 0 20 -77.673080532 294.052533675 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
119 6536 71 -60 -85.770466389 273.209493055 1 0 0 0 -0.092965378 -0.995669342 0 0.995669342 -0.092965378
120 6536 71 60 -85.770466389 273.209493055 1 0 0 0 -0.092965378 -0.995669342 0 0.995669342 -0.092965378
121 99455 15 0 -77.673080532 294.052533675 1 0 0 0 -0.092965378 -0.995669342 0 0.995669342 -0.092965378
122 4519 71 -40 -85.770466389 273.209493055 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
123 4519 71 40 -85.770466389 273.209493055 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
124 32054 4 -40 -89.489081514 313.036266733 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
125 32054 4 40 -89.489081514 313.036266733 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
126 6536 71 0 -47.803000274 296.841495019 0 0 1 0.995669342 -0.092965378 0 0.092965378 0.995669342 0
127 6536 71 0 -27.889613435 298.700802581 0 0 1 0.995669342 -0.092965378 0 0.092965378 0.995669342 0
128 3737 0 0 -49.662307836 316.754881857 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
129 3737 0 0 -29.748920997 318.61418942 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
130 32073 71 0 -47.803000274 296.841495019 0 -1 0 0.995669342 0 -0.092965378 0.092965378 0 0.995669342
131 3713 71 0 -7.976226596 300.560110143 0 1 0 -0.092965378 0 0.995669342 0.995669342 0 0.092965378
132 3713 71 -20 -49.662307836 316.754881857 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
133 3713 71 -40 -49.662307836 316.754881857 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
134 3713 71 -20 -29.748920997 318.61418942 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
135 3713 71 -40 -29.748920997 318.61418942 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
136 3713 71 20 -49.662307836 316.754881857 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
137 3713 71 40 -49.662307836 316.754881857 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
138 3713 71 20 -29.748920997 318.61418942 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
139 3713 71 40 -29.748920997 318.61418942 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
140 32524 71 -60 10.07785268 322.332804544 0 1 0 -0.092965378 0 0.995669342 0.995669342 0 0.092965378
141 32524 71 60 10.07785268 322.332804544 0 1 0 -0.092965378 0 0.995669342 0.995669342 0 0.092965378
142 3713 71 -80 -49.662307836 316.754881857 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
143 3713 71 -80 -29.748920997 318.61418942 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
144 3713 71 80 -49.662307836 316.754881857 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
145 3713 71 80 -29.748920997 318.61418942 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
146 32524 71 -40 69.818013196 327.910727231 Yxz
147 32523 4 -60 69.818013196 287.910727231 Yxz
148 32523 4 -60 69.818013196 367.910727231 Yxz
149 6558 1 -60 69.818013196 267.910727231 xyz
150 6558 1 -60 69.818013196 307.910727231 xyz
151 6558 1 -60 69.818013196 347.910727231 xyz
152 6558 1 -60 69.818013196 387.910727231 xyz
153 32524 71 40 69.818013196 327.910727231 Yxz
154 32523 4 60 69.818013196 287.910727231 Yxz
155 32523 4 60 69.818013196 367.910727231 Yxz
156 6558 1 60 69.818013196 267.910727231 XyZ
157 6558 1 60 69.818013196 307.910727231 XyZ
158 6558 1 60 69.818013196 347.910727231 XyZ
159 6558 1 60 69.818013196 387.910727231 XyZ
160 32556a 19 -60 69.818013196 327.910727231 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
161 32524 71 -80 69.818013196 327.910727231 Yxz
162 32556a 19 60 69.818013196 327.910727231 -1 0 0 0 0.995669342 0.092965378 0 0.092965378 -0.995669342
163 32524 71 80 69.818013196 327.910727231 Yxz
164 3705 0 -70 49.904626356 326.051419671 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
165 3705 0 70 49.904626356 326.051419671 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
166 32123a 14 -105 49.904626356 326.051419671 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
167 32123a 14 105 49.904626356 326.051419671 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
168 4185b 72 -95 49.904626356 326.051419671 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
169 4185b 72 95 49.904626356 326.051419671 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
170 2815 0 -95 49.904626356 326.051419671 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
171 2815 0 95 49.904626356 326.051419671 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
172 3713 71 -80 49.904626356 326.051419671 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
173 3713 71 -40 49.904626356 326.051419671 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
174 3713 71 80 49.904626356 326.051419671 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
175 3713 71 40 49.904626356 326.051419671 0 0 1 0.092965378 0.995669342 0 -0.995669342 0.092965378 0
176 95646 15 0 -213.469332539 -80.192543702 1 0 0 0 0.995669342 -0.092965378 0 0.092965378 0.995669342
""")

steps = [
    step(PARTS, 1, 3, (0.5, -0.55, 0.87),  # 1
         "Lay the large motor on the table with the red hub at the front. Push a 12L axle halfway through the red hub. Push another halfway through the last hole of the foot at the rear.",
         "Legg den store motoren på bordet med det røde navet foran. Skyv en 12L-aksel halvveis gjennom det røde navet. Skyv en til halvveis gjennom det bakerste hullet i foten bak.",
         "Положите большой мотор на стол красной ступицей вперёд. Вставьте ось 12L до середины в красную ступицу. Вторую вставьте до середины в самое заднее отверстие крепления сзади.",
         "Lege den großen Motor mit der roten Nabe nach vorn auf den Tisch. Schiebe eine 12L-Achse halb durch die rote Nabe. Schiebe eine zweite halb durch das hinterste Loch des Fußes hinten.",
         move=[([2], (196.5, 0, 0)), ([3], (195.5, 0, 0))]),
    step(PARTS, 4, 7, (0.26, -0.85, 0.97),  # 2
         "Push a black pin into each side of the foot, into the hole nearest the red hub. Press a grey 11L beam onto each side. Hole 1 goes onto the rear axle, hole 3 onto the black pin and hole 10 onto the front axle.",
         "Trykk en svart pinne inn i hver side av foten, i hullet nærmest det røde navet. Trykk en grå 11L-bjelke på hver side. Hull 1 går på bakakselen, hull 3 på den svarte pinnen og hull 10 på forakselen.",
         "Вставьте с каждой стороны крепления чёрный штифт в отверстие, ближайшее к красной ступице. Наденьте с каждой стороны серую балку 11L. Отверстие 1 садится на заднюю ось, отверстие 3 на чёрный штифт, отверстие 10 на переднюю ось.",
         "Stecke auf jeder Seite des Fußes einen schwarzen Stift in das Loch, das der roten Nabe am nächsten ist. Drücke auf jede Seite einen grauen 11L-Balken. Loch 1 kommt auf die hintere Achse, Loch 3 auf den schwarzen Stift und Loch 10 auf die vordere Achse.",
         move=[([4], (-50, 0, 0)), ([5], (50, 0, 0)), ([6], (-135.5, 0, 0)), ([7], (135.5, 0, 0))]),
    step(PARTS, 8, 11, (-0.26, -0.55, 0.97),  # 3
         "Find the row of three holes on top of the motor, behind the red hub. Push a long blue pin halfway through its first and last hole. Press a white 15L beam onto each side with holes 1 and 3, long end forward.",
         "Finn raden med tre hull oppå motoren, bak det røde navet. Trykk en lang blå pinne halvveis gjennom det første og det siste hullet. Trykk en hvit 15L-bjelke på hver side med hull 1 og 3, den lange enden fremover.",
         "Найдите ряд из трёх отверстий сверху на моторе, позади красной ступицы. Вставьте длинный синий штифт до середины через его первое и последнее отверстие. Наденьте с каждой стороны белую балку 15L отверстиями 1 и 3, длинным концом вперёд.",
         "Suche oben auf dem Motor hinter der roten Nabe die Reihe mit drei Löchern. Schiebe je einen langen blauen Stift halb durch ihr erstes und letztes Loch. Drücke auf jede Seite einen weißen 15L-Balken mit Loch 1 und 3, das lange Ende nach vorn.",
         move=[([8], (-72, 0, 0)), ([9], (-72, 0, 0)), ([10], (-138, 0, 0)), ([11], (48, 0, 0))]),
    step(PARTS, 12, 19, (-0.26, -0.55, 0.97),  # 4
         "Push black pins from the outside into holes 4 and 9 of each white beam. Press an upright red 3L beam onto the rear pin with its lowest hole. Press a white L beam onto the front pin, short arm down, long arm back.",
         "Trykk svarte pinner utenfra inn i hull 4 og 9 på hver hvite bjelke. Trykk en rød 3L-bjelke loddrett på den bakre pinnen med det nederste hullet. Trykk en hvit L-bjelke på den fremre pinnen, med kort arm ned og lang arm bakover.",
         "Вставьте снаружи чёрные штифты в отверстия 4 и 9 каждой белой балки. Наденьте на задний штифт вертикально красную балку 3L нижним отверстием. Наденьте на передний штифт белую L-балку: короткое плечо вниз, длинное назад.",
         "Stecke von außen schwarze Stifte in Loch 4 und 9 jedes weißen Balkens. Drücke auf den hinteren Stift einen roten 3L-Balken senkrecht mit dem untersten Loch. Drücke auf den vorderen Stift einen weißen Winkel, kurzer Arm nach unten, langer Arm nach hinten.",
         move=[([12], (-50, 0, 0)), ([13], (-50, 0, 0)), ([14], (50, 0, 0)), ([15], (50, 0, 0)), ([16], (-101.8, 0, 0)), ([17], (101.8, 0, 0)), ([18], (-106.1, 0, 0)), ([19], (106.1, 0, 0))]),
    step(PARTS, 20, 27, (-0.26, -0.55, 0.97),  # 5
         "Push a black pin from the outside into the top hole of each red beam. Push three more into holes 2, 4 and 5 of each long arm.",
         "Trykk en svart pinne utenfra inn i det øverste hullet på hver røde bjelke. Trykk tre til inn i hull 2, 4 og 5 på hver lange arm.",
         "Вставьте снаружи чёрный штифт в верхнее отверстие каждой красной балки. Ещё по три вставьте в отверстия 2, 4 и 5 каждого длинного плеча.",
         "Stecke von außen einen schwarzen Stift in das oberste Loch jedes roten Balkens. Stecke drei weitere in Loch 2, 4 und 5 jedes langen Arms.",
         move=[([20], (-50, 0, 0)), ([21], (-50, 0, 0)), ([22], (-50, 0, 0)), ([23], (-50, 0, 0)), ([24], (50, 0, 0)), ([25], (50, 0, 0)), ([26], (50, 0, 0)), ([27], (50, 0, 0))]),
    step(PARTS, 28, 29, (-0.71, -0.55, 0.71),  # 6
         "Press a white 15L beam onto the four upper pins on each side. Use holes 2, 3, 5 and 7, counted from the front. The long end points to the rear.",
         "Trykk en hvit 15L-bjelke på de fire øverste pinnene på hver side. Bruk hull 2, 3, 5 og 7, talt forfra. Den lange enden peker bakover.",
         "Наденьте с каждой стороны белую балку 15L на четыре верхних штифта. Используйте отверстия 2, 3, 5 и 7, считая спереди. Длинный конец смотрит назад.",
         "Drücke auf jeder Seite einen weißen 15L-Balken auf die vier oberen Stifte. Nimm Loch 2, 3, 5 und 7, von vorn gezählt. Das lange Ende zeigt nach hinten.",
         move=[([28], (-66, 0, 0)), ([29], (66, 0, 0))]),
    step(PARTS, 30, 36, (-0.5, -0.35, -0.87),  # 7
         "For a crossbar, push black pins from below into holes 2 and 10 of a grey 11L beam. Press a grey block onto each with its round hole, both cross holes on the same side. Push black pins from above into holes 4 and 8.",
         "Til en tverrbjelke trykker du svarte pinner nedenfra inn i hull 2 og 10 på en grå 11L-bjelke. Trykk en grå kloss på hver med det runde hullet, begge krysshullene på samme side. Trykk svarte pinner ovenfra inn i hull 4 og 8.",
         "Для поперечной балки вставьте снизу чёрные штифты в отверстия 2 и 10 серой балки 11L. Наденьте на каждый серый блок круглым отверстием, оба крестовых отверстия с одной стороны. Вставьте сверху чёрные штифты в отверстия 4 и 8.",
         "Stecke für einen Querbalken schwarze Stifte von unten in Loch 2 und 10 eines grauen 11L-Balkens. Drücke auf jeden einen grauen Block mit dem runden Loch, beide Kreuzlöcher auf derselben Seite. Stecke schwarze Stifte von oben in Loch 4 und 8.",
         show=range(30, 37),
         move=[([31], (0, 49.9, 4.7)), ([32], (0, 49.9, 4.7)), ([33], (0, 99.5, 9.3)), ([34], (0, 99.5, 9.3)), ([35], (0, -49.9, -4.7)), ([36], (0, -49.9, -4.7))]),
    step(PARTS, 37, 43, (0.5, -0.55, 0.87),  # 8
         "Build a second crossbar in the same way. In the picture it is turned around.",
         "Bygg en ny tverrbjelke på samme måte. På bildet er den snudd.",
         "Соберите вторую поперечную балку так же. На рисунке она развёрнута.",
         "Baue einen zweiten Querbalken genauso. Im Bild ist er umgedreht.",
         show=range(37, 44),
         move=[([38], (0, 49.9, 4.7)), ([39], (0, 49.9, 4.7)), ([40], (0, 99.5, 9.3)), ([41], (0, 99.5, 9.3)), ([42], (0, -49.9, -4.7)), ([43], (0, -49.9, -4.7))]),
    step(PARTS, 44, 43, (-0.5, -0.55, 0.87),  # 9
         "Set both crossbars on the upper white beams from above. The grey blocks sit outside the beams and point to each other.",
         "Sett begge tverrbjelkene ned på de øverste hvite bjelkene. De grå klossene sitter utenfor bjelkene og peker mot hverandre.",
         "Поставьте обе поперечные балки сверху на верхние белые балки. Серые блоки находятся снаружи балок и обращены друг к другу.",
         "Setze beide Querbalken von oben auf die oberen weißen Balken. Die grauen Blöcke sitzen außen an den Balken und zeigen zueinander.",
         move=[(range(30, 44), (0, -110, 0))],
         arrows=[[[-60, -194, -190], [-60, -94, -190]], [[-60, -216, 49], [-60, -116, 49]], [[60, -194, -190], [60, -94, -190]], [[60, -216, 49], [60, -116, 49]]]),
    step(PARTS, 44, 47, (-0.5, -0.35, 0.87),  # 10
         "Push a red 2L axle from the outside through each grey block into the white beam. At the rear use hole 2, at the front hole 4, both counted from their own end. Lift the frame by the crossbars: they must hold.",
         "Trykk en rød 2L-aksel utenfra gjennom hver grå kloss og inn i den hvite bjelken. Bak bruker du hull 2, foran hull 4, begge talt fra sin egen ende. Løft rammen etter tverrbjelkene: de skal sitte fast.",
         "Вставьте снаружи через каждый серый блок красную ось 2L в белую балку. Сзади это отверстие 2, спереди отверстие 4, каждое считайте от своего конца. Поднимите раму за поперечные балки: они должны держаться.",
         "Schiebe von außen durch jeden grauen Block eine rote 2L-Achse in den weißen Balken. Hinten nimmst du Loch 2, vorn Loch 4, jeweils vom eigenen Ende gezählt. Hebe den Rahmen an den Querbalken an: Sie müssen halten.",
         move=[([44], (-69.4, 0, 0)), ([45], (-69.4, 0, 0)), ([46], (69.4, 0, 0)), ([47], (69.4, 0, 0))]),
    step(PARTS, 48, 55, (-0.71, -0.55, 0.71),  # 11
         "Slide two grey bushes onto each axle end, up to the grey beam.",
         "Skyv to grå bøssinger på hver akselende, helt inntil den grå bjelken.",
         "Наденьте на каждый конец осей по две серые втулки вплотную к серой балке.",
         "Schiebe auf jedes Achsende zwei graue Buchsen bis an den grauen Balken.",
         move=[([48, 49], (-99.5, 0, 0)), ([50, 51], (-99.5, 0, 0)), ([52, 53], (99.5, 0, 0)), ([54, 55], (99.5, 0, 0))]),
    step(PARTS, 56, 57, (-1, -0.12, 0.08),  # 12
         "Lay two black sprockets on the table, their centres 9L apart (72 mm). Turn both until one arm of each cross hole points to the other sprocket. The second picture shows right and wrong.",
         "Legg to svarte beltehjul på bordet med sentrene 9L fra hverandre (72 mm). Drei begge til én arm av hvert krysshull peker mot det andre hjulet. Det andre bildet viser riktig og galt.",
         "Положите на стол две чёрные звёздочки, расстояние между центрами 9L (72 мм). Поверните обе так, чтобы один луч каждого крестового отверстия смотрел на другую звёздочку. Второй рисунок показывает, как правильно и как неправильно.",
         "Lege zwei schwarze Kettenräder auf den Tisch, ihre Mitten 9L auseinander (72 mm). Drehe beide, bis ein Arm jedes Kreuzlochs zum anderen Rad zeigt. Das zweite Bild zeigt richtig und falsch.",
         show=[56, 57], focus=[55, 56]),
    step(PARTS, 58, 68, (-1, -0.35, 0.3),  # 13
         "Snap eleven track links together, flat faces outwards. Lay the chain over the top and round the front sprocket. Check that both crosses still stand the same way.",
         "Klikk elleve belteledd sammen med de flate sidene ut. Legg kjeden over toppen og rundt det fremre hjulet. Sjekk at begge kryssene fortsatt står likt.",
         "Соедините одиннадцать звеньев гусеницы плоскими сторонами наружу. Положите цепь сверху и вокруг передней звёздочки. Проверьте, что оба креста по-прежнему стоят одинаково.",
         "Stecke elf Kettenglieder zusammen, die flachen Seiten nach außen. Lege die Kette oben über die Räder und um das vordere Rad. Prüfe, dass beide Kreuze noch gleich stehen.",
         show=range(56, 58),
         arrows=[[[-100, -135, -150], [-100, -62, -143]], [[-100, -150, -40], [-100, -77, -33]]]),
    step(PARTS, 69, 79, (-1, -0.35, 0.3),  # 14
         "Snap eleven more links together. Close the loop from below and round the rear sprocket. Check both crosses once more.",
         "Klikk elleve ledd til sammen. Lukk ringen nedenfra og rundt det bakre hjulet. Sjekk begge kryssene en gang til.",
         "Соедините ещё одиннадцать звеньев. Замкните кольцо снизу и вокруг задней звёздочки. Ещё раз проверьте оба креста.",
         "Stecke elf weitere Glieder zusammen. Schließe den Ring von unten und um das hintere Rad. Prüfe beide Kreuze noch einmal.",
         show=range(56, 69),
         arrows=[[[-100, 160, -130], [-100, 87, -137]], [[-100, 145, -20], [-100, 72, -27]]]),
    step(PARTS, 80, 92, (-1, -0.35, 0.3),  # 15
         "Begin the second track in the same way with two sprockets and eleven links. Both crosses must stand the same way again.",
         "Begynn på det andre beltet på samme måte med to hjul og elleve ledd. Begge kryssene må stå likt igjen.",
         "Начните так же вторую гусеницу с двух звёздочек и одиннадцати звеньев. Оба креста снова должны стоять одинаково.",
         "Beginne die zweite Kette genauso mit zwei Rädern und elf Gliedern. Beide Kreuze müssen wieder gleich stehen.",
         show=range(80, 93),
         arrows=[[[100, -135, -150], [100, -62, -143]], [[100, -150, -40], [100, -77, -33]]]),
    step(PARTS, 93, 103, (-1, -0.35, 0.3),  # 16
         "Close the second loop with eleven more links. Check its crosses too.",
         "Lukk den andre ringen med elleve ledd til. Sjekk kryssene her også.",
         "Замкните второе кольцо ещё одиннадцатью звеньями. Проверьте кресты и здесь.",
         "Schließe den zweiten Ring mit elf weiteren Gliedern. Prüfe auch hier die Kreuze.",
         show=range(80, 93),
         arrows=[[[100, 160, -130], [100, 87, -137]], [[100, 145, -20], [100, 72, -27]]]),
    step(PARTS, 104, 103, (-0.3, -1.3, 0.75),  # 17
         "Slide one closed track with both sprockets onto the left axle ends, up to the grey bushes. Turn the free rear axle by hand until it fits.",
         "Skyv det ene lukkede beltet med begge hjulene inn på de venstre akselendene, helt inntil de grå bøssingene. Drei den løse bakakselen for hånd til den passer.",
         "Наденьте одну замкнутую гусеницу с обеими звёздочками на левые концы осей вплотную к серым втулкам. Поворачивайте свободную заднюю ось рукой, пока она не войдёт.",
         "Schiebe eine geschlossene Kette mit beiden Rädern auf die linken Achsenden bis an die grauen Buchsen. Drehe die freie hintere Achse von Hand, bis sie passt.",
         show=range(1, 80),
         move=[(range(56, 80), (-190, 0, 0))]),
    step(PARTS, 104, 105, (-0.9, -0.4, 0.5),  # 18
         "Lock both left axle ends with a yellow half bush.",
         "Lås begge de venstre akselendene med en gul halvbøssing.",
         "Закрепите оба левых конца осей жёлтой полувтулкой.",
         "Sichere beide linken Achsenden mit einer gelben halben Buchse.",
         show=range(1, 80),
         move=[([104, 105], (-75, 0, 0))]),
    step(PARTS, 106, 105, (0.3, -1.3, 0.75),  # 19
         "Slide the second track onto the right axle ends in the same way. If it fits only one axle, its crosses stand differently. Then push its two sprockets together, turn one until the crosses match, and try again.",
         "Skyv det andre beltet inn på de høyre akselendene på samme måte. Hvis det bare passer på én aksel, står kryssene ulikt. Skyv da de to hjulene mot hverandre, drei det ene til kryssene står likt, og prøv igjen.",
         "Так же наденьте вторую гусеницу на правые концы осей. Если она садится только на одну ось, её кресты стоят по-разному. Тогда сдвиньте обе её звёздочки друг к другу, поверните одну, чтобы кресты совпали, и попробуйте снова.",
         "Schiebe die zweite Kette genauso auf die rechten Achsenden. Passt sie nur auf eine Achse, stehen ihre Kreuze verschieden. Schiebe dann ihre beiden Räder zueinander, drehe eines, bis die Kreuze gleich stehen, und versuche es noch einmal.",
         move=[(range(80, 104), (190, 0, 0))]),
    step(PARTS, 106, 107, (0.9, -0.4, 0.5),  # 20
         "Lock both right axle ends with a yellow half bush. Turn the tracks by hand: they must run evenly and must not rub on the motor.",
         "Lås begge de høyre akselendene med en gul halvbøssing. Drei beltene for hånd: de skal gå jevnt og ikke gni mot motoren.",
         "Закрепите оба правых конца осей жёлтой полувтулкой. Поверните гусеницы рукой: они должны двигаться ровно и не тереться о мотор.",
         "Sichere beide rechten Achsenden mit einer gelben halben Buchse. Drehe die Ketten von Hand: Sie müssen gleichmäßig laufen und dürfen nicht am Motor reiben.",
         move=[([106, 107], (75, 0, 0))]),
    step(PARTS, 108, 113, (-0.26, -0.55, 0.97),  # 21
         "Push black pins from the outside into holes 1 and 3 of both lower white beams, counted from the front. Press a grey 9L beam onto each pair with its rear holes 1 and 3. The beams make the frame longer.",
         "Trykk svarte pinner utenfra inn i hull 1 og 3 på begge de nederste hvite bjelkene, talt forfra. Trykk en grå 9L-bjelke på hvert par med hull 1 og 3 bakfra. Bjelkene gjør rammen lengre.",
         "Вставьте снаружи чёрные штифты в отверстия 1 и 3 обеих нижних белых балок, считая спереди. Наденьте на каждую пару серую балку 9L отверстиями 1 и 3, считая сзади. Балки удлиняют раму.",
         "Stecke von außen schwarze Stifte in Loch 1 und 3 der beiden unteren weißen Balken, von vorn gezählt. Drücke auf jedes Paar einen grauen 9L-Balken mit Loch 1 und 3 von hinten. Die Balken verlängern den Rahmen.",
         move=[([108], (-50, 0, 0)), ([109], (-50, 0, 0)), ([110], (50, 0, 0)), ([111], (50, 0, 0)), ([112], (-113.7, 0, 0)), ([113], (113.7, 0, 0))]),
    step(PARTS, 114, 120, (0.5, -0.35, -0.87),  # 22
         "On the table, stand black pins in four holes of a grey 7L beam: both end holes and the two holes beside the middle. Press a grey block onto each end pin with its round hole. The cross holes are at the rear.",
         "Sett svarte pinner i fire hull på en grå 7L-bjelke på bordet: begge endehullene og de to hullene ved siden av midten. Trykk en grå kloss på hver av endepinnene med det runde hullet. Krysshullene er bak.",
         "На столе вставьте чёрные штифты в четыре отверстия серой балки 7L: в оба крайних и в два рядом со средним. Наденьте на каждый крайний штифт серый блок круглым отверстием. Крестовые отверстия сзади.",
         "Stecke auf dem Tisch schwarze Stifte in vier Löcher eines grauen 7L-Balkens: in beide Endlöcher und in die zwei Löcher neben der Mitte. Drücke auf jeden Endstift einen grauen Block mit dem runden Loch. Die Kreuzlöcher sind hinten.",
         show=range(114, 121),
         move=[([115], (0, -49.9, -4.7)), ([116], (0, -49.9, -4.7)), ([117], (0, -49.9, -4.7)), ([118], (0, -49.9, -4.7)), ([119], (0, -99.5, -9.3)), ([120], (0, -99.5, -9.3))]),
    step(PARTS, 121, 121, (0.5, -0.55, -0.87),  # 23
         "Press the medium motor onto the two middle pins, cable socket up. The red output is above the middle hole. The tab with three holes is at the front.",
         "Trykk den mellomstore motoren på de to midterste pinnene med kabelkontakten opp. Den røde utgangen er over midthullet. Fliken med tre hull er foran.",
         "Наденьте средний мотор на два средних штифта гнездом кабеля вверх. Красный выход находится над средним отверстием. Выступ с тремя отверстиями находится спереди.",
         "Drücke den mittleren Motor auf die beiden mittleren Stifte, die Kabelbuchse nach oben. Der rote Abtrieb steht über dem mittleren Loch. Die Lasche mit drei Löchern ist vorn.",
         show=range(114, 121),
         move=[([121], (0, -64.1, -6))]),
    step(PARTS, 122, 125, (-0.26, -0.55, 0.97),  # 24
         "Bring the motor up between the two front beams, the grey blocks outside. Push a 3L axle through each block and hole 3 of the beam, counted from the front, into the motor. Push a red stop pin from the outside into the front hole.",
         "Før motoren opp nedenfra mellom de to fremre bjelkene med de grå klossene utenfor. Skyv en 3L-aksel gjennom hver kloss og hull 3 i bjelken, talt forfra, og inn i motoren. Trykk en rød stoppinne utenfra inn i det fremste hullet.",
         "Подведите мотор снизу между двумя передними балками, серые блоки снаружи. Вставьте ось 3L через каждый блок и отверстие 3 балки, считая спереди, в мотор. Вставьте снаружи красный штифт с упором в самое переднее отверстие.",
         "Führe den Motor von unten zwischen die beiden vorderen Balken, die grauen Blöcke außen. Schiebe eine 3L-Achse durch jeden Block und Loch 3 des Balkens, von vorn gezählt, in den Motor. Stecke von außen einen roten Stoppstift in das vorderste Loch.",
         move=[(range(114, 122), (0, 0, 0)), ([122], (-91.4, 0, 0)), ([123], (91.4, 0, 0)), ([124], (-72, 0, 0)), ([125], (72, 0, 0))],
         arrows=[[[0, 75, 310], [0, -45, 300]]]),
    step(PARTS, 126, 129, (-0.87, -0.55, 0.5),  # 25
         "Build the ski holder on the table. Push a 10L axle halfway through the round hole of two grey blocks. Both axles stick out equally far on the left and right.",
         "Bygg skiholderen på bordet. Skyv en 10L-aksel halvveis gjennom det runde hullet i to grå klosser. Begge akslene stikker like langt ut til venstre og høyre.",
         "Соберите на столе держатель лыж. Вставьте по оси 10L до середины в круглое отверстие двух серых блоков. Обе оси выступают слева и справа одинаково.",
         "Baue auf dem Tisch den Skihalter. Schiebe je eine 10L-Achse halb durch das runde Loch von zwei grauen Blöcken. Beide Achsen stehen links und rechts gleich weit über.",
         show=range(126, 130),
         move=[([128, 129], (-150, 0, 0)), ([126], (48, 0, 0)), ([127], (48, 0, 0))]),
    step(PARTS, 130, 131, (-0.97, -0.55, -0.26),  # 26
         "Lay one block on the other, both axles at the front. Push a 5L axle from above through both cross holes. Push a grey bush onto its lower end until flush.",
         "Legg den ene klossen oppå den andre, med begge akslene foran. Skyv en 5L-aksel ovenfra gjennom begge krysshullene. Trykk en grå bøssing på den nedre enden til den er helt i flukt.",
         "Положите один блок на другой, обе оси спереди. Вставьте сверху ось 5L через оба крестовых отверстия. Наденьте на её нижний конец серую втулку вровень с концом оси.",
         "Lege einen Block auf den anderen, beide Achsen vorn. Schiebe eine 5L-Achse von oben durch beide Kreuzlöcher. Stecke eine graue Buchse bündig auf ihr unteres Ende.",
         show=range(126, 130),
         move=[([130], (0, -108.9, -10.2)), ([131], (0, 47.8, 4.4))]),
    step(PARTS, 132, 139, (-0.87, -0.55, 0.5),  # 27
         "Slide two grey bushes onto each end of both axles, up to the blocks.",
         "Skyv to grå bøssinger på hver ende av begge akslene, helt inntil klossene.",
         "Наденьте на каждый конец обеих осей по две серые втулки вплотную к блокам.",
         "Schiebe auf jedes Ende beider Achsen zwei graue Buchsen bis an die Blöcke.",
         show=range(126, 132),
         move=[([132, 133], (-119.5, 0, 0)), ([134, 135], (-119.5, 0, 0)), ([136, 137], (119.5, 0, 0)), ([138, 139], (119.5, 0, 0))]),
    step(PARTS, 140, 145, (-0.71, -0.55, 0.71),  # 28
         "Slide a grey 7L beam onto both axles on each side with its two top holes. It hangs down as a leg. Push a grey bush onto all four axle ends, close to the leg.",
         "Skyv en grå 7L-bjelke på begge akslene på hver side med de to øverste hullene. Den henger ned som et bein. Trykk en grå bøssing på alle fire akselendene, nær beinet.",
         "Наденьте с каждой стороны на обе оси серую балку 7L двумя верхними отверстиями. Она свисает вниз как нога. Наденьте на все четыре конца осей по серой втулке рядом с ногой.",
         "Schiebe auf jeder Seite einen grauen 7L-Balken mit den beiden obersten Löchern auf beide Achsen. Er hängt als Bein nach unten. Stecke auf alle vier Achsenden eine graue Buchse nahe an das Bein.",
         show=range(126, 140),
         move=[([140], (-89.2, 0, 0)), ([141], (89.2, 0, 0)), ([142], (-117.2, 0, 0)), ([143], (-117.2, 0, 0)), ([144], (117.2, 0, 0)), ([145], (117.2, 0, 0))]),
    step(PARTS, 146, 152, (-0.97, -0.85, 0.26),  # 29
         "Lay two red 3L beams on a grey 7L beam with one hole free between them. Push long blue pins, long end first, through the end holes of the red beams into holes 1, 3, 5 and 7. This is the left ski.",
         "Legg to røde 3L-bjelker på en grå 7L-bjelke med ett ledig hull mellom dem. Trykk lange blå pinner, lang ende først, gjennom endehullene på de røde bjelkene og inn i hull 1, 3, 5 og 7. Dette er den venstre skien.",
         "Положите две красные балки 3L на серую балку 7L, между ними одно свободное отверстие. Вставьте длинные синие штифты длинным концом через крайние отверстия красных балок в отверстия 1, 3, 5 и 7. Это левая лыжа.",
         "Lege zwei rote 3L-Balken auf einen grauen 7L-Balken, zwischen ihnen bleibt ein Loch frei. Schiebe lange blaue Stifte mit dem langen Ende voran durch die Endlöcher der roten Balken in Loch 1, 3, 5 und 7. Das ist der linke Ski.",
         show=range(146, 153),
         move=[([146], (0, 0, 0)), ([147, 148], (-72, 0, 0)), (range(149, 153), (-160, 0, 0))]),
    step(PARTS, 153, 159, (0.97, -0.85, -0.26),  # 30
         "Build the right ski in the same way. Both skis are alike.",
         "Bygg den høyre skien på samme måte. Begge skiene er like.",
         "Соберите правую лыжу так же. Обе лыжи одинаковые.",
         "Baue den rechten Ski genauso. Beide Ski sind gleich.",
         show=range(153, 160),
         move=[([153], (0, 0, 0)), ([154, 155], (72, 0, 0)), (range(156, 160), (160, 0, 0))]),
    step(PARTS, 160, 161, (-0.71, -0.55, 0.71),  # 31
         "Hold the left ski against the inside of its leg, the leg between the red beams. Push a smooth tan pin, long end first, from outside through the lowest hole of the leg into hole 4. Press a grey 7L beam onto the short ends.",
         "Hold den venstre skien mot innsiden av beinet, med beinet mellom de røde bjelkene. Trykk en glatt beige pinne, lang ende først, utenfra gjennom det nederste hullet i beinet og inn i hull 4. Trykk en grå 7L-bjelke på de fem korte endene.",
         "Держите левую лыжу у внутренней стороны её ноги, нога между красными балками. Вставьте снаружи гладкий бежевый штифт длинным концом через нижнее отверстие ноги в отверстие 4. Наденьте серую балку 7L на пять коротких концов.",
         "Halte den linken Ski an die Innenseite seines Beins, das Bein zwischen den roten Balken. Schiebe einen glatten beigen Stift mit dem langen Ende voran von außen durch das unterste Loch des Beins in Loch 4. Drücke einen grauen 7L-Balken auf die fünf kurzen Enden.",
         show=range(126, 153),
         move=[(range(146, 153), (62, 0, 0)), ([160], (-70, 0, 0)), ([161], (-150, 0, 0))],
         drop=[3]),
    step(PARTS, 162, 163, (-0.71, -0.85, 0.71),  # 32
         "Fit the right ski to the right leg in the same way. Tip both skis by hand: they must move freely until a red beam touches the leg.",
         "Fest den høyre skien til det høyre beinet på samme måte. Vipp begge skiene for hånd: de skal gå lett til en rød bjelke berører beinet.",
         "Так же прикрепите правую лыжу к правой ноге. Наклоните обе лыжи рукой: они должны двигаться свободно, пока красная балка не коснётся ноги.",
         "Befestige den rechten Ski genauso am rechten Bein. Kippe beide Ski von Hand: Sie müssen frei gehen, bis ein roter Balken das Bein berührt.",
         show=range(126, 162),
         move=[(range(153, 160), (-52, 0, 0)), ([162], (70, 0, 0)), ([163], (150, 0, 0))],
         drop=[4]),
    step(PARTS, 164, 171, (-0.6, -0.55, 0.8),  # 33
         "Build two small wheels on the table. Push a yellow half bush onto one end of a 4L axle until flush. Pull a black tyre onto a narrow grey pulley and slide it up to the half bush.",
         "Bygg to småhjul på bordet. Trykk en gul halvbøssing på den ene enden av en 4L-aksel til den er helt i flukt. Trekk et svart dekk på en smal grå remskive og skyv den helt inntil halvbøssingen.",
         "Соберите на столе два маленьких колеса. Наденьте на один конец оси 4L жёлтую полувтулку вровень с концом. Наденьте чёрную шину на узкий серый шкив и сдвиньте его вплотную к полувтулке.",
         "Baue auf dem Tisch zwei kleine Räder. Stecke auf ein Ende einer 4L-Achse eine gelbe halbe Buchse, bis sie bündig ist. Ziehe einen schwarzen Reifen auf eine schmale graue Riemenscheibe und schiebe sie bis an die halbe Buchse.",
         show=range(164, 172),
         move=[([164, 165], (0, 0, 0)), ([166], (-50, 0, 0)), ([168], (105, 0, 0)), ([170], (150, 0, 0)), ([167], (50, 0, 0)), ([169], (-105, 0, 0)), ([171], (-150, 0, 0))],
         apart=[([165, 167, 169, 171], (210, 0, 0))]),
    step(PARTS, 172, 173, (-0.75, -0.45, 0.75),  # 34
         "Slide a grey bush onto one axle, up to the pulley. Push the axle from the outside through the second hole from the bottom of the left leg. Lock it inside with another grey bush: the small wheel must turn easily.",
         "Skyv en grå bøssing på den ene akselen, helt inntil remskiven. Skyv akselen utenfra gjennom det nest nederste hullet i det venstre beinet. Lås den på innsiden med en ny grå bøssing: småhjulet skal gå lett rundt.",
         "Наденьте на одну ось серую втулку вплотную к шкиву. Вставьте ось снаружи через второе снизу отверстие левой ноги. Закрепите её изнутри ещё одной серой втулкой: маленькое колесо должно легко вращаться.",
         "Schiebe auf eine Achse eine graue Buchse bis an die Riemenscheibe. Schiebe die Achse von außen durch das zweite Loch von unten des linken Beins. Sichere sie innen mit einer weiteren grauen Buchse: Das kleine Rad muss sich leicht drehen.",
         show=list(range(126, 165))+[166, 168, 170],
         move=[([164, 166, 168, 170], (-155, 0, 0)), ([172], (-70, 0, 0)), ([173], (62, 0, 0))]),
    step(PARTS, 174, 175, (0.75, -0.45, 0.75),  # 35
         "Fit the other small wheel to the right leg in the same way.",
         "Fest det andre småhjulet på det høyre beinet på samme måte.",
         "Так же установите второе маленькое колесо на правую ногу.",
         "Befestige das andere kleine Rad genauso am rechten Bein.",
         show=range(126, 174),
         move=[([165, 167, 169, 171], (155, 0, 0)), ([174], (70, 0, 0)), ([175], (-55, 0, 0))]),
    step(PARTS, 176, 175, (-0.5, -0.55, 0.87),  # 36
         "Lift the model. Push the upright axle from below through the grey 7L beam into the red output, skis to the front. Pull down gently: the axle must hold.",
         "Løft modellen. Skyv den loddrette akselen nedenfra gjennom den grå 7L-bjelken og inn i den røde motorutgangen, med skiene fremover. Dra forsiktig ned: akselen skal sitte fast.",
         "Поднимите модель. Вставьте вертикальную ось снизу через серую балку 7L в красный выход мотора, лыжи смотрят вперёд. Осторожно потяните вниз: ось должна держаться.",
         "Hebe das Modell an. Schiebe die senkrechte Achse von unten durch den grauen 7L-Balken in den roten Motorabtrieb, die Ski nach vorn. Ziehe vorsichtig nach unten: Die Achse muss halten.",
         move=[(range(126, 176), (0, 84.8, 7.9))]),
    step(PARTS, 176, 176, (-0.87, -0.55, 0.5),  # 37
         "Press the EV3 with the battery fitted onto the four black pins until it sits flat. Ports A–D point to the front. For a new battery, pull it straight up again.",
         "Trykk EV3-klossen med batteriet på plass ned på de fire svarte pinnene til den ligger flatt. Port A–D peker fremover. Dra den rett opp igjen når du skal bytte batteri.",
         "Наденьте блок EV3 с установленной батареей на четыре чёрных штифта, чтобы он лежал ровно. Порты A–D смотрят вперёд. Чтобы сменить батарею, снимите его прямо вверх.",
         "Drücke den EV3-Stein mit eingesetzter Batterie auf die vier schwarzen Stifte, bis er flach aufliegt. Die Anschlüsse A–D zeigen nach vorn. Zum Batteriewechsel ziehst du ihn gerade nach oben ab.",
         move=[([176], (0, -65.7, -6.1))],
         drop=[2]),
    step(PARTS, 177, 176, (-0.95, -0.6, 0.65),  # 38
         "Plug the 25 cm cable into the steering motor and into port A. Port A is the outer port on the left side.",
         "Koble kabelen på 25 cm til styremotoren og til port A. Port A er den ytterste porten på venstre side.",
         "Подключите кабель 25 см к рулевому мотору и к порту A. Порт A крайний с левой стороны.",
         "Stecke das 25-cm-Kabel in den Lenkmotor und in Anschluss A. Anschluss A ist der äußere Anschluss auf der linken Seite.",
         move=[([121, 176], (0, 0, 0))], zoom=45,
         arrows=[[[0, -265, 294], [-10, -300, 268], [-70, -300, 200], [-85, -255, 125], [-62, -215, 100], [-57, -200, 62]]]),
    step(PARTS, 177, 176, (-1, -0.6, 0.35),  # 39
         "Plug the 35 cm cable into the large motor at the rear. Lead it along the left side, above the track, into port B. Wind the spare cable round the left end of the front crossbar, away from the track.",
         "Koble kabelen på 35 cm til den store motoren bak. Før den langs venstre side, over beltet, og inn i port B. Surr resten av kabelen rundt den venstre enden av den fremre tverrbjelken, unna beltet.",
         "Подключите кабель 35 см к большому мотору сзади. Проведите его вдоль левой стороны над гусеницей в порт B. Намотайте лишний кабель на левый конец передней поперечной балки, подальше от гусеницы.",
         "Stecke das 35-cm-Kabel hinten in den großen Motor. Führe es an der linken Seite über der Kette entlang in Anschluss B. Wickle das übrige Kabel um das linke Ende des vorderen Querbalkens, weg von der Kette.",
         move=[([1, 37, 176], (0, 0, 0))], zoom=45,
         arrows=[[[0, -20, -242], [-20, -30, -275], [-92, -85, -250], [-105, -105, -120], [-108, -140, 30], [-75, -185, 105], [-35, -215, 115], [-29, -198, 62]]]),
    step(PARTS, 177, 176, (-0.5, -0.55, 0.87),  # 40
         "Set the model on the table: both small wheels and the rear ends of both tracks must touch it. Turn the steering 20° to each side by hand. Carry the model by the frame, not by the skis.",
         "Sett modellen på bordet: begge småhjulene og bakendene av begge beltene skal berøre det. Drei styringen 20° til hver side for hånd. Bær modellen i rammen, ikke i skiene.",
         "Поставьте модель на стол: оба маленьких колеса и задние концы обеих гусениц должны его касаться. Поверните руль рукой на 20° в каждую сторону. Переносите модель за раму, а не за лыжи.",
         "Stelle das Modell auf den Tisch: Beide kleinen Räder und die hinteren Enden beider Ketten müssen ihn berühren. Drehe die Lenkung von Hand 20° zu jeder Seite. Trage das Modell am Rahmen, nicht an den Ski.",
         move=[(range(126, 176), (0, 0, 0))],
         arrows=[[[-125, 30, 290], [-142, 30, 330], [-144, 30, 375], [-128, 30, 420]], [[125, 30, 420], [142, 30, 375], [144, 30, 330], [128, 30, 290]]]),
]

cables = "25 cm, 35 cm"
notes = [
    ("You need the sets 45544 and 45560, no extra parts.",
     "Du trenger settene 45544 og 45560, ingen ekstra deler.",
     "Нужны наборы 45544 и 45560, других деталей не требуется.",
     "Du brauchst die Sets 45544 und 45560, keine weiteren Teile."),
    ("Fit the battery in the EV3 first. The rechargeable pack and the plain cover both fit.",
     "Sett batteriet i EV3-klossen først. Både det oppladbare batteriet og det vanlige dekselet passer.",
     "Сначала вставьте батарею в блок EV3. Подходят и аккумулятор, и обычная крышка.",
     "Setze zuerst den Akku oder die Batterien in den EV3-Stein. Akku und normale Abdeckung passen beide."),
    ("Front, left and right are as seen by a driver. The skis are at the front, the tracks at the rear. Count all holes from the rear.",
     "Foran, venstre og høyre er slik en fører ser det. Skiene er foran, beltene bak. Tell alle hull bakfra.",
     "Перед, лево и право указаны, как их видит водитель. Лыжи спереди, гусеницы сзади. Все отверстия считайте сзади.",
     "Vorn, links und rechts gelten aus Sicht des Fahrers. Die Ski sind vorn, die Ketten hinten. Zähle alle Löcher von hinten."),
    ("Positive speed on B drives forward. Both tracks always run at the same speed, so make wide turns, by calculation about 0.6 m in radius or more. Let motor A hold its position while driving.",
     "Positiv fart på B kjører fremover. Begge beltene går alltid like fort, så ta vide svinger, etter beregning med omtrent 0,6 m radius eller mer. La motor A holde stillingen mens du kjører.",
     "Положительная скорость на B ведёт вперёд. Обе гусеницы всегда движутся с одинаковой скоростью, поэтому делайте широкие повороты, по расчёту радиусом около 0,6 м или больше. Во время езды мотор A должен удерживать положение.",
     "Positive Geschwindigkeit an B fährt vorwärts. Beide Ketten laufen immer gleich schnell, fahre deshalb weite Kurven, nach Rechnung mit etwa 0,6 m Radius oder mehr. Lass Motor A beim Fahren seine Stellung halten."),
    ("The two small wheels grip and steer on a hard floor. Flat skis alone would only slide there, and the model would drive almost straight on. For a deep, soft carpet you can take the small wheels off. The EV3 is not waterproof: do not drive in real snow.",
     "De to småhjulene griper og styrer på et hardt gulv. Flate ski alene ville bare skli der, og modellen ville kjøre nesten rett frem. På et tykt, mykt teppe kan du ta av småhjulene. EV3 tåler ikke vann: ikke kjør i ekte snø.",
     "Два маленьких колеса цепляются за твёрдый пол и поворачивают модель. Одни плоские лыжи там только скользили бы, и модель ехала бы почти прямо. На толстом мягком ковре маленькие колёса можно снять. EV3 боится воды: не ездите по настоящему снегу.",
     "Die beiden kleinen Räder greifen auf hartem Boden und lenken. Flache Ski allein würden dort nur rutschen, und das Modell führe fast geradeaus. Auf einem dicken, weichen Teppich kannst du die kleinen Räder abnehmen. Der EV3 ist nicht wasserdicht: Fahre nicht in echtem Schnee."),
    ("The tracks slope on purpose. On a hard floor only their rear ends touch the ground.",
     "Beltene skråner med vilje. På et hardt gulv er det bare bakendene som berører underlaget.",
     "Гусеницы наклонены намеренно. На твёрдом полу земли касаются только их задние концы.",
     "Die Ketten stehen absichtlich schräg. Auf hartem Boden berühren nur ihre hinteren Enden den Untergrund."),
    ("The steering has no stops. Start with straight skis and steer at most 20° to each side.",
     "Styringen har ingen stoppere. Start med rette ski og styr høyst 20° til hver side.",
     "У руля нет упоров. Начинайте с прямых лыж и поворачивайте не больше чем на 20° в каждую сторону.",
     "Die Lenkung hat keine Anschläge. Starte mit geraden Ski und lenke höchstens 20° zu jeder Seite."),
]

def crosses(name="steps/12-detail.png"):
    """Both sprockets straight from the side: right, and wrong with the rear one turned by one notch."""
    from PIL import Image, ImageDraw
    from PIL.PngImagePlugin import PngInfo
    root = Path(__file__).resolve().parent
    out = Path(sys.argv[sys.argv.index("--output") + 1]) if "--output" in sys.argv else root
    scratch = Path(sys.argv[1]).resolve()
    with Image.open(out / name) as old:
        text = dict(old.text)
    good = [[p, c, [x, y, z], list(m)] for p, c, x, y, z, m in (PARTS[56], PARTS[57])]
    c, s = cos(radians(36)), sin(radians(36))
    m = good[1][3]
    turned = m[:3] + [c*a - s*b for a, b in zip(m[3:6], m[6:])] + [s*a + c*b for a, b in zip(m[3:6], m[6:])]
    bad = [good[0], good[1][:3] + [turned]]
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        jobs = [[f"{k}.png", [-1, 0, .093], rows, 0, 700, []] for k, rows in enumerate((good, bad))]
        subprocess.run(["node", str(root.parent / "fieldplates.cjs"), str(scratch / "fll-642-cad.json"), tmp],
                       input=json.dumps([{}, jobs, False]).encode(), check=True)
        views = [Image.open(Path(tmp) / f"{k}.png").convert("RGBA") for k in range(2)]
    w, h = views[0].size
    sheet = Image.new("RGBA", (w + 170, 2*h + 60))
    draw = ImageDraw.Draw(sheet)
    for k, view in enumerate(views):
        top = k*(h + 60)
        sheet.alpha_composite(view, (170, top))
        y = top + h//2
        if k:
            for line in (((25, y-50), (125, y+50)), ((25, y+50), (125, y-50))):
                draw.line(line, fill=(200, 30, 30, 255), width=20)
        else:
            draw.line(((20, y+5), (60, y+45), (130, y-50)), fill=(9, 176, 107, 255), width=20, joint="curve")
    info = PngInfo()
    for key, value in text.items():
        info.add_text(key, value)
    sheet.save(out / name, pnginfo=info)


if __name__ == "__main__":
    build(__file__, "Twin Trail", steps, cables, notes, cover=[0.95, -0.45, 1], front=[0.12, -0.2, 1], back=[-0.12, -0.2, -1], underside=[0.24, 1, 0.16])
    if "--data-only" not in sys.argv:
        crosses()
