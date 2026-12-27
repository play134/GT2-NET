# watch_pause.ps1 [SECS]: when either emulator pauses, say how long ago the PC last had keyboard/mouse input (time only) and which window was in front
param([int]$Secs=70)
Add-Type @'
using System;using System.Runtime.InteropServices;
public class U{public struct L{public uint s;public uint t;}[DllImport("user32.dll")]public static extern bool GetLastInputInfo(ref L l);
[DllImport("user32.dll")]public static extern IntPtr GetForegroundWindow();[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);
public static uint Ago(){L l=new L();l.s=8;GetLastInputInfo(ref l);return unchecked((uint)Environment.TickCount-l.t);}}
'@
$e=(Get-Date).AddSeconds($Secs);$seen=@{}
while((Get-Date) -lt $e){foreach($i in 'A','B'){$f="$PSScriptRoot\..\emulator\$i\ipc\paused.txt"
if((Test-Path $f) -and -not $seen[$i]){$seen[$i]=1;$p=0;[U]::GetWindowThreadProcessId([U]::GetForegroundWindow(),[ref]$p)|Out-Null
"{0:HH:mm:ss.f} {1} pausou; ultima entrada ha {2} ms; janela da frente e do emulador: {3}" -f (Get-Date),$i,[U]::Ago(),((Get-Process -Id $p).ProcessName -match 'pcsx')}};Start-Sleep -Milliseconds 100}
"fim; ultima entrada ha $([U]::Ago()) ms"
