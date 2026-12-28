# Emulator A (cd_patched) queued as "gt2" on the master server, played by tools\bot.py, for a remote player.
#   powershell -ExecutionPolicy Bypass -File tools\live.ps1 [-Server HOST:PORT]      start (or restart)
#   ... -Direct   no server: the PS1's bridge runs on this PC with --hdlc --udp-bind 127.0.0.1:8912 --peer 127.0.0.1:8911
#   powershell -ExecutionPolicy Bypass -File tools\live.ps1 -Stop                    stop
# The bridge only connects out to the server; local sockets stay on 127.0.0.1. The PS1's bridge is not touched.
# Logs in emulator\: bot.log (screens, races), cable_nbA.log (queue, MATCH). Stops only what it started.
param([string]$Server = 'master.wallnet.com.br:51134', [switch]$Stop, [switch]$Direct)
$root = Split-Path $PSScriptRoot -Parent; $emu = Join-Path $root 'emulator'; $pidfile = Join-Path $emu 'live.pids'
if (Test-Path $pidfile) {
    $all = @(Get-CimInstance Win32_Process -Filter "name='python.exe'")
    $ids = @(Get-Content $pidfile | ForEach-Object { [int]$_ })
    # a pid may have been reused: only python processes running this project's scripts (and their children)
    $own = @($all | Where-Object { $ids -contains $_.ProcessId -and $_.CommandLine -match 'tools/(cable|bot)\.py' } | ForEach-Object { $_.ProcessId })
    $kids = @($all | Where-Object { $own -contains $_.ParentProcessId } | ForEach-Object { $_.ProcessId })
    foreach ($i in $own + $kids) { try { Stop-Process -Id $i -Force -ErrorAction Stop } catch {} }
    Remove-Item $pidfile
}
& "$PSScriptRoot\stop_emulator.ps1" -Inst A | Out-Null
if ($Stop) { 'stopped'; return }
function Start-Detached([string]$log, [string]$argline) {
    $p = Start-Process -FilePath python -ArgumentList $argline -WorkingDirectory $root -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $emu $log) -RedirectStandardError (Join-Path $emu ($log -replace '\.log$', '.err'))
    Add-Content $pidfile $p.Id
}
Start-Detached 'live_cable.log' "-u -I tools/cable.py $(if ($Direct) { '' } else { "--server $Server " })--only A"
Start-Sleep 3
Remove-Item (Join-Path $emu 'A\ipc\req') -ErrorAction SilentlyContinue
& "$PSScriptRoot\start_emulator.ps1" -Inst A -PatchedDisc -Sio1Port 8921 | Out-Null
Start-Sleep 5
Start-Detached 'bot.log' '-u -I tools/bot.py -i A'
'started'
