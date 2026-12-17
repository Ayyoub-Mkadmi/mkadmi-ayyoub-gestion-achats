param([string]$Pac='pac')
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot\.."
if (!(Test-Path .tools/SmartProcureFlows/src/Other/Solution.xml)) {
    & $Pac solution init --publisher-name SmartProcure --publisher-prefix spr --outputDirectory .tools/SmartProcureFlows
    if ($LASTEXITCODE) {throw 'Solution init failed'}
}
python powerautomate/build.py
if ($LASTEXITCODE) {throw 'Definition generation failed'}
python powerautomate/solution.py
if ($LASTEXITCODE) {throw 'Solution generation failed'}
& $Pac solution pack --folder .tools/flow-src --zipfile .tools/SmartProcureTenant.zip --packagetype Unmanaged
if ($LASTEXITCODE) {throw 'Flow solution failed'}
& $Pac solution create-settings --solution-zip .tools/SmartProcureTenant.zip --settings-file .tools/rebind-template.json
if ($LASTEXITCODE) {throw 'Binding template failed'}
