param([string]$Pac='pac',[string]$Environment)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\.."
if (!(Test-Path .tools/legacy/CanvasManifest.json)) {
    if (!$Environment) {throw 'Fournir -Environment avec URL Dataverse.'}
    & $Pac canvas create --environment $Environment --connector-display-name SmartProcure --msapp .tools/SmartProcure-base.msapp
    if ($LASTEXITCODE) {throw 'Canvas create failed'}
    & $Pac canvas unpack --msapp .tools/SmartProcure-base.msapp --sources .tools/legacy --layout Experimental
    if ($LASTEXITCODE) {throw 'Canvas unpack failed'}
}
python powerapps/prepare.py
if ($LASTEXITCODE) {throw 'Source conversion failed'}
python powerapps/pack.py
if ($LASTEXITCODE) {throw 'Power Fx conversion failed'}
& $Pac canvas pack --sources .tools/spfx --msapp powerapps/SmartProcure.msapp --layout Experimental --overwrite
if ($LASTEXITCODE) {throw 'Canvas pack failed'}
if (!(Test-Path .tools/SmartProcureCanvas/src/Other/Solution.xml)) {
    & $Pac solution init --publisher-name SmartProcure --publisher-prefix spr --outputDirectory .tools/SmartProcureCanvas
    if ($LASTEXITCODE) {throw 'Solution init failed'}
}
python powerapps/solution.py
if ($LASTEXITCODE) {throw 'Canvas metadata failed'}
& $Pac solution pack --folder .tools/SmartProcureCanvas/src --zipfile .tools/SmartProcureCanvas.zip --packagetype Unmanaged
if ($LASTEXITCODE) {throw 'Canvas solution failed'}
