#!/bin/sh
# st2.sh OUT : link counters, garages and a side-by-side screenshot of both instances
cd "$(dirname "$0")/.."; for i in A B; do (python -I tools/emu.py -i $i shot analysis/st_$i.png >/dev/null) & done; wait
python -I tools/linkstat.py; python -I tools/sheet.py "$1" analysis/st_A.png analysis/st_B.png
