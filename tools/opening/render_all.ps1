# Renders both opening clips. Output: out\final\intro\f_0001.png ... and out\final\enter\f_0101.png ...
$ErrorActionPreference = 'Continue'
Set-Location $PSScriptRoot
$blender = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
$log = Join-Path $PSScriptRoot 'out\final\render.log'
New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot 'out\final') | Out-Null
"START $(Get-Date -Format o)" | Out-File $log
& $blender -b --factory-startup -P room.py -- --mode anim --range 1-72 --res 1920 --samples 256 --haze 0.006 --screen tex\screen_home.png --out out\final\intro 2>&1 | Select-String -Pattern 'DEVICE|Saved|Error|Traceback' | Out-File $log -Append
& $blender -b --factory-startup -P room.py -- --mode anim --range 101-142 --res 1920 --samples 256 --haze 0.006 --screen tex\screen_home.png --out out\final\enter 2>&1 | Select-String -Pattern 'DEVICE|Saved|Error|Traceback' | Out-File $log -Append
"END $(Get-Date -Format o)" | Out-File $log -Append
