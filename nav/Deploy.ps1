#Requires -RunAsAdministrator
[CmdletBinding()]
param([string]$Instance='DynamicsNAV110',[switch]$InstallAL,[switch]$RegisterAL,[switch]$EnableOData)
$ErrorActionPreference='Stop'
. "$env:ProgramFiles\Microsoft Dynamics NAV\110\Service\NavAdminTool.ps1"
if ($EnableOData) {
    Set-NAVServerConfiguration -ServerInstance $Instance -KeyName ODataServicesEnabled -KeyValue true
    Set-NAVServerConfiguration -ServerInstance $Instance -KeyName SOAPServicesEnabled -KeyValue true
    Restart-NAVServerInstance -ServerInstance $Instance -Force
}
if ($InstallAL) {
    $file=(Resolve-Path "$PSScriptRoot\..\.tools\SmartProcure.app").Path
    if (!(Get-NAVAppInfo -ServerInstance $Instance | Where-Object Name -eq SmartProcure)) {
        Publish-NAVApp -ServerInstance $Instance -Path $file -SkipVerification
    }
    Sync-NAVTenant -ServerInstance $Instance -Mode Sync -Force
    Sync-NAVApp -ServerInstance $Instance -Name SmartProcure -Force
    Install-NAVApp -ServerInstance $Instance -Name SmartProcure
}
if ($RegisterAL -or $InstallAL) {
    $serviceFile=(Resolve-Path "$PSScriptRoot\..\.tools\SPServices.app").Path
    if (!(Get-NAVAppInfo -ServerInstance $Instance | Where-Object Name -eq "SP Services")) {
        Publish-NAVApp -ServerInstance $Instance -Path $serviceFile -SkipVerification
    }
    Sync-NAVTenant -ServerInstance $Instance -Mode Sync -Force
    Sync-NAVApp -ServerInstance $Instance -Name "SP Services" -Force
    Install-NAVApp -ServerInstance $Instance -Name "SP Services"
} elseif (!(Get-NAVWebService -ServerInstance $Instance | Where-Object ServiceName -eq SPRequests)) {
    New-NAVWebService -ServerInstance $Instance -ObjectType Page -ObjectId 50100 -ServiceName SPRequests -Published $true
}
Get-NAVWebService -ServerInstance $Instance | Where-Object ServiceName -eq SPRequests




