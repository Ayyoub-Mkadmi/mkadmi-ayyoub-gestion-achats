[CmdletBinding()]
param([string]$Python='python',[switch]$UseQA)
$ErrorActionPreference='Stop'
$project=Split-Path $PSScriptRoot -Parent
Set-Location $project
$company=if ($UseQA) {'SP%20QA'} else {'CRONUS%20UK%20Ltd.'}
$env:SP_NAV="http://localhost:7048/DynamicsNAV110/ODataV4/Company('$company')/SPRequests"
$env:SP_ACTORS=Join-Path $project '.tools\actors.json'
$login=[Security.Principal.WindowsIdentity]::GetCurrent().Name.ToUpperInvariant()
$requests=Invoke-RestMethod -UseDefaultCredentials -Uri $env:SP_NAV
if (!(Test-Path $env:SP_ACTORS)) {
    if (!($requests.value | Where-Object OwnerId -eq $login)) {
        throw 'Aucune demande de cet utilisateur. Renseigner .tools/actors.json avec les profils NAV de test.'
    }
    $roles=Get-Content bridge/actors.example.json -Raw | ConvertFrom-Json
    $roles.PSObject.Properties.Remove('LAB\EMMA')
    $roles | Add-Member -MemberType NoteProperty -Name $login -Value @('Employee','emma@example.invalid')
    $roles | ConvertTo-Json -Depth 4 | Set-Content $env:SP_ACTORS -Encoding UTF8
}
if (Test-Path .tools/bridge/flask) {
    $env:PYTHONPATH="$project\.tools\bridge;$env:PYTHONPATH"
}
Write-Output 'SmartProcure | API sur 127.0.0.1:5081 uniquement. Ctrl+C pour quitter.'
& $Python bridge/api.py
