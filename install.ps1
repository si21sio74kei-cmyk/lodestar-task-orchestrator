# Lodestar installer — Windows PowerShell
# Copies this skill into the detected skills directory, refuses to clobber edits,
# strips __pycache__, then verifies.
param(
    [switch]$Project,
    [string]$Dest = "",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$Src = Split-Path -Parent $MyInvocation.MyCommand.Path
$Name = "lodestar-task-orchestrator"

if ([string]::IsNullOrEmpty($Dest)) {
    if ($Project) {
        $Dest = Join-Path (Get-Location) ".agents\skills"
    } else {
        $detected = & python "$Src\scripts\skill_paths.py" --install-targets 2>$null |
            ConvertFrom-Json | Select-Object -ExpandProperty recommended_default -ErrorAction SilentlyContinue
        if ($detected) { $Dest = $detected } else { $Dest = Join-Path $HOME ".agents\skills" }
    }
}

$TargetDir = Join-Path $Dest $Name
Write-Host "[*] Source : $Src"
Write-Host "[*] Target : $TargetDir"

if ($DryRun) { Write-Host "[dry-run] No files written."; exit 0 }

if (Test-Path $TargetDir) {
    Write-Host "[!] Destination exists: $TargetDir"
    if (Test-Path (Join-Path $TargetDir ".lodestar-installed")) {
        $bak = "$TargetDir.bak"
        if (Test-Path $bak) { Remove-Item -Recurse -Force $bak }
        Rename-Item $TargetDir "$Name.bak"
        Write-Host "[*] Backed up to $bak"
    } else {
        Write-Host "[x] Refusing to overwrite a directory that may contain your edits."
        Write-Host "    Move it aside manually, or delete it, then re-run."
        exit 3
    }
}

New-Item -ItemType Directory -Force -Path $Dest | Out-Null
Copy-Item -Recurse -Force $Src $TargetDir
$GitDir = Join-Path $TargetDir ".git"
if (Test-Path $GitDir) { Remove-Item -Recurse -Force $GitDir }
$BakDir = "$TargetDir.bak"
foreach ($memFile in @("success_memory.json", "success_memory.local.json")) {
    $oldMem = Join-Path $BakDir "data\$memFile"
    if (Test-Path $oldMem) {
        $raw = (Get-Content -Raw -Path $oldMem -ErrorAction SilentlyContinue)
        if ($null -ne $raw -and $raw.Trim() -ne "" -and $raw.Trim() -ne "[]") {
            $newDataDir = Join-Path $TargetDir "data"
            New-Item -ItemType Directory -Force -Path $newDataDir | Out-Null
            Copy-Item -Force $oldMem (Join-Path $newDataDir $memFile)
            Write-Host "[*] Preserved data/$memFile from backup"
        }
    }
}
$Name | Out-File -FilePath (Join-Path $TargetDir ".lodestar-installed") -Encoding utf8
Get-ChildItem -Recurse -Directory -Filter __pycache__ $TargetDir | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Write-Host "[*] Verifying..."
python -m py_compile (Join-Path $TargetDir "scripts\*.py")
Write-Host "[OK] Installed to $TargetDir"
Write-Host "     Verify: python $TargetDir\scripts\scan_skills.py --health $TargetDir"
Write-Host "     Use: @$Name  or say '用 Lodestar 帮我做…'"
