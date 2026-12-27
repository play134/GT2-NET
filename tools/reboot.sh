#!/bin/sh
# [DISC=1] reboot.sh INST... : restart the given consoles with the driver (DISC=1: from the image in cd_patched) and bring them to the ARCADE MODE menu
cd "$(dirname "$0")/.."; M="-PatchedExe ${EXE:-gt2_net.exe}"; [ -n "$DISC" ] && M=-PatchedDisc
for i in "$@"; do P=8921; [ $i = B ] && P=8922; rm -f emulator/$i/ipc/req
powershell -NoProfile -ExecutionPolicy Bypass -Command "& tools/stop_emulator.ps1 $i; Start-Sleep 1; & tools/start_emulator.ps1 $i $M -Sio1Port $P" > emulator/up$i.log 2>&1 < /dev/null; done
sleep 4; for i in "$@"; do timeout 75 python -I tools/menustate.py $i > emulator/m$i.log 2>&1 & done; wait
for i in "$@"; do tail -n 1 emulator/m$i.log; done
