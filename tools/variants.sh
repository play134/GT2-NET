#!/bin/sh
# variants.sh : test builds next to gt2_net.exe, each with its own map (build/NAME.map); gt2_net last, so patch/gt2.map is the real one
cd "$(dirname "$0")/.."; b(){ n=$1; shift; python -I patch/build_patch.py analysis/extracted/SCUS_944.55 build/$n.exe "$@" && cp patch/gt2.map build/$n.map; }
b gt2_slow -D CDLAG=40; b gt2_an -D FAKEAN; b gt2_net
