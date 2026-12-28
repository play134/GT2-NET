#!/bin/sh
# t_mix.sh : both consoles from the menu: a Time Trial (A) and a Local race (B), back to the menu, then a linked race with one console switched off
cd "$(dirname "$0")/.."
(python tools/t_one.py A UP,.5 && python - <<'P'
import sys;sys.path.insert(0,'tools');sys.argv=['x']
import play as P
while P.cursor('A')!=0:P.tap('A','UP')
P
python tools/t_one.py A CROSS,4 @m0 DOWN*2 @m1 CROSS,4 CROSS,3 CROSS,3 CROSS,3 CROSS,3 CROSS,3 until:race wait:8 gas:4 @m2 exit) &
(python tools/t_one.py B local CROSS,3 CROSS,2 2:CROSS,2 CROSS,2.2 2:CROSS,2.2 CROSS,2.2 2:CROSS,2.2 CROSS,2.2 2:CROSS,2.2 CROSS,2 CROSS,2 until:race wait:6 gas:6 @m0 wait:6 @m1 exit) & wait
python tools/t_in.py
