#!/bin/sh
# mkimg.sh [EXE] : put build/EXE (default gt2_net.exe) into cd_patched and check the image. The emulators must not have it open.
cd "$(dirname "$0")/.."; python -I ../DUKE-NET/tools/inject_exe.py "disc/Gran Turismo 2 (Arcade Mode) (v1.1).cue" cd_patched SCUS_944.55 build/${1:-gt2_net.exe} 2>&1 | tail -2; python -I tools/imgcheck.py | tail -2
