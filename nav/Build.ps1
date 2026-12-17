param([Parameter(Mandatory)][string]$Compiler)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\.."
New-Item -ItemType Directory -Force .tools | Out-Null
python nav/generate.py
if ($LASTEXITCODE) {throw 'Generation failed'}
& $Compiler /project:nav/al /out:.tools/SmartProcure.app /packagecachepath:nav/al/.alpackages
if ($LASTEXITCODE) {throw 'Compilation failed'}
