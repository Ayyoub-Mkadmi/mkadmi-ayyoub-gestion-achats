#Requires -RunAsAdministrator
param([switch]$CreateCopy,[switch]$Install)
$ErrorActionPreference='Stop'
$instance='DynamicsNAV110'
. "$env:ProgramFiles\Microsoft Dynamics NAV\110\Service\NavAdminTool.ps1" | Out-Null
if ($CreateCopy) {
    Copy-NAVCompany -ServerInstance $instance -SourceCompanyName 'CRONUS UK Ltd.' -DestinationCompanyName 'SP QA' -Force
}
if ($Install) {
    $app=(Resolve-Path "$PSScriptRoot\..\.tools\SPTests.app").Path
    if (!(Get-NAVAppInfo -ServerInstance $instance | Where-Object Name -eq 'SP QA Checks')) {
        Publish-NAVApp -ServerInstance $instance -Path $app -SkipVerification
    }
    Sync-NAVTenant -ServerInstance $instance -Mode Sync -Force
    Sync-NAVApp -ServerInstance $instance -Name 'SP QA Checks' -Force
    if (!(Get-NAVAppInfo -ServerInstance $instance -Tenant default | Where-Object Name -eq 'SP QA Checks')) {
        Install-NAVApp -ServerInstance $instance -Name 'SP QA Checks'
    }
}
Invoke-NAVCodeunit -ServerInstance $instance -CompanyName 'SP QA' -CodeunitId 50105 -Force
