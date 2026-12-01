# BIM Tasks - check or repair the program files (2026-12-01). -Repair: back up, put the known-good copy back,
# restart ONLY our ports (8797/8798), and undo automatically if the system does not answer afterwards.
param([switch]$Repair)
$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = 'C:\BIM_Tasks_Server'
if (-not (Test-Path "$Root\app\main.py")) {
    $Root = (Read-Host 'ما لقيت C:\BIM_Tasks_Server. اكتب مسار مجلد النظام').Trim('"', ' ')
    if (-not (Test-Path "$Root\app\main.py")) { Write-Host 'المسار غير صحيح.' -ForegroundColor Red; exit 1 }
}
$Py = "$Root\.venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { $Py = 'python' }
$Desk = [Environment]::GetFolderPath('Desktop')
$Out = "$Desk\BIM_Repair_Report.txt"
New-Item -ItemType Directory -Force -Path "$Root\logs" | Out-Null

if (-not $Repair) {
    & $Py -I "$Here\repair.py" check $Root $Here 2>&1 | Tee-Object -FilePath $Out
    Write-Host ''
    Write-Host "التقرير انحفظ على سطح المكتب: BIM_Repair_Report.txt - افتحه وانسخ كل يلي فيه وابعته." -ForegroundColor Green
    exit 0
}

Write-Host 'رح يرجّع ملفات البرنامج للنسخة السليمة. البيانات (المهام والموظفين والمرفقات) ما بتنلمس.' -ForegroundColor Yellow
$a = Read-Host 'اكتب نعم للمتابعة'
if ($a.Trim() -ne 'نعم') { Write-Host 'تم الإلغاء، ما تغيّر شي.'; exit 0 }
Start-Transcript -Path "$Root\logs\repair_$(Get-Date -Format yyyyMMdd_HHmmss).log" | Out-Null

function Stop-Bim {
    foreach ($t in '\BIM Tasks\LAN', 'BIM Tasks External 8798') { schtasks /End /TN $t 2>$null | Out-Null }
    # Only OUR ports: other systems on this server are also uvicorn app.main:app (8070, 8080).
    Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" |
        Where-Object { $_.CommandLine -match 'uvicorn' -and $_.CommandLine -match 'app\.main:app' -and $_.CommandLine -match '--port\s+(8797|8798)\b' } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    for ($i = 0; $i -lt 15; $i++) { if (-not (netstat -ano | Select-String -Pattern ':(8797|8798)\s.*LISTENING')) { return }; Start-Sleep 2 }
}
function Start-Bim {
    schtasks /Run /TN '\BIM Tasks\LAN' 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) { Start-Process -FilePath "$Root\RUN_LAN.cmd" -WorkingDirectory $Root -WindowStyle Minimized }
    schtasks /Run /TN 'BIM Tasks External 8798' 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) { Start-Process -FilePath "$Root\RUN_EXTERNAL.cmd" -WorkingDirectory $Root -WindowStyle Minimized }
}
function Healthy {
    for ($i = 0; $i -lt 40; $i++) {
        try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 4 'http://127.0.0.1:8797/health' -ErrorAction Stop | Out-Null; return $true } catch { Start-Sleep 2 }
    }
    return $false
}

Write-Host '== 1/3 ايقاف النظام' -ForegroundColor Cyan
Stop-Bim
Write-Host '== 2/3 نسخة احتياطية وارجاع الملفات السليمة' -ForegroundColor Cyan
$log = & $Py -I "$Here\repair.py" repair $Root $Here 2>&1
$log | Tee-Object -FilePath $Out
$Bk = ($log | Select-String '^BACKUP=(.*)$' | ForEach-Object { $_.Matches[0].Groups[1].Value } | Select-Object -First 1)
Write-Host '== 3/3 تشغيل النظام' -ForegroundColor Cyan
Start-Bim
if (Healthy) {
    Write-Host ''
    Write-Host 'تمام: النظام رجع وعم يشتغل بالملفات السليمة.' -ForegroundColor Green
    Write-Host "الملفات القديمة (يلي عدّلتها) محفوظة هون: $Bk" -ForegroundColor Green
} elseif ($Bk) {
    Write-Host 'النظام ما اشتغل بعد الإصلاح. عم رجّع الملفات متل ما كانت...' -ForegroundColor Red
    Stop-Bim
    & $Py -I "$Here\repair.py" undo $Root $Here $Bk 2>&1 | Tee-Object -FilePath $Out -Append
    Start-Bim
    Write-Host 'رجعت كل شي متل ما كان. ابعت ملف BIM_Repair_Report.txt من سطح المكتب.' -ForegroundColor Yellow
} else {
    Write-Host 'ما قدرت اعمل نسخة احتياطية، ما تغيّر شي. ابعت ملف BIM_Repair_Report.txt من سطح المكتب.' -ForegroundColor Yellow
    Start-Bim
}
Stop-Transcript | Out-Null
