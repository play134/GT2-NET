#!/bin/sh
# topick.sh [ROWA ROWB] : from the ARCADE MODE menu to the course screen; A picks ROWA in Home, B ROWB in Guest
cd "$(dirname "$0")/.."; N="python -I tools/nav.py -i"
$N A DOWN@.8 CROSS@.5 >/dev/null & $N B DOWN@.8 CROSS@.5 >/dev/null & wait; sleep 4
$N A CROSS@2.5 >/dev/null; R=${1:-1}; Q=${2:-2}
$N A DOWN*3@.6 CROSS@2 DOWN*$R@.6 >/dev/null & $N B DOWN*4@.6 CROSS@2 DOWN*$Q@.6 >/dev/null & wait
for k in 1 2; do $N A CROSS@2.2 >/dev/null & $N B CROSS@2.2 >/dev/null & wait; done
