# Recreate the scheduled task \BIM Tasks\LAN (port 8797 + workers) after the folder move of 2026-12-01: the report showed
# it missing while "BIM Tasks External 8798" exists. Same trigger, account and settings as the external task.
# Does NOT start or stop anything: the LAN process already running keeps running; the task takes over at the next boot.
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$Root = 'C:\BIM_Tasks\Server'
if (-not (Test-Path "$Root\RUN_LAN.cmd")) { Write-Host "ما لقيت $Root\RUN_LAN.cmd" -ForegroundColor Red; exit 1 }
$have = Get-ScheduledTask -TaskPath '\BIM Tasks\' -TaskName 'LAN' -ErrorAction SilentlyContinue
if ($have) { Write-Host 'مهمة LAN موجودة من قبل. ما غيّرت شي.' -ForegroundColor Green; exit 0 }
$ext = Get-ScheduledTask -TaskName 'BIM Tasks External 8798' -ErrorAction SilentlyContinue
$act = New-ScheduledTaskAction -Execute "$Root\RUN_LAN.cmd" -WorkingDirectory $Root
if ($ext) {
    Register-ScheduledTask -TaskPath '\BIM Tasks\' -TaskName 'LAN' -Action $act -Trigger $ext.Triggers -Principal $ext.Principal -Settings $ext.Settings | Out-Null
} else {
    $set = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -StartWhenAvailable
    $pr = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
    Register-ScheduledTask -TaskPath '\BIM Tasks\' -TaskName 'LAN' -Action $act -Trigger (New-ScheduledTaskTrigger -AtStartup) -Principal $pr -Settings $set | Out-Null
}
$t = Get-ScheduledTask -TaskPath '\BIM Tasks\' -TaskName 'LAN'
Write-Host "تمام: انعملت مهمة LAN. بتشغّل $(($t.Actions | Select-Object -First 1).Execute) عند تشغيل السيرفر." -ForegroundColor Green
Write-Host 'النظام الشغّال هلأ ما توقف.' -ForegroundColor Green
