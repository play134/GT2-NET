#!/bin/sh
# up.sh : start A and B with the driver over the emulated cable (cable.py must be running) and go to the ARCADE MODE menu
cd "$(dirname "$0")/.."; rm -f emulator/A/ipc/req emulator/B/ipc/req
powershell -NoProfile -ExecutionPolicy Bypass -Command "& tools/start_emulator.ps1 A -PatchedExe gt2_net.exe -Sio1Port 8921; & tools/start_emulator.ps1 B -PatchedExe gt2_net.exe -Sio1Port 8922" > emulator/up.log 2>&1 < /dev/null
sleep 5; (timeout 60 python -I tools/menustate.py A 2>&1 | tail -1 & timeout 60 python -I tools/menustate.py B 2>&1 | tail -1 & wait)
python -I tools/linkstat.py 2>&1 | tail -2
