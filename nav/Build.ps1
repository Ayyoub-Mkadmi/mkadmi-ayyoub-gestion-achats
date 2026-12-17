param([Parameter(Mandatory)][string]$Compiler)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\.."
New-Item -ItemType Directory -Force .tools | Out-Null
python nav/generate.py
if ($LASTEXITCODE) {throw 'Generation failed'}
& $Compiler /project:nav/al /out:.tools/SmartProcure.app /packagecachepath:nav/al/.alpackages
if ($LASTEXITCODE) {throw 'Compilation failed'}
& $Compiler /project:nav/services /out:.tools/SPServices.app /packagecachepath:nav/al/.alpackages
if ($LASTEXITCODE) {throw 'Service compilation failed'}
Copy-Item .tools/SmartProcure.app nav/al/.alpackages -Force
& $Compiler /project:nav/demo /out:.tools/SPDemo.app /packagecachepath:nav/al/.alpackages
if ($LASTEXITCODE) {throw 'Demo compilation failed'}
python nav/access.py
& $Compiler /project:nav/access /out:.tools/SPAccess.app /packagecachepath:nav/al/.alpackages
if ($LASTEXITCODE) {throw 'Permissions compilation failed'}
