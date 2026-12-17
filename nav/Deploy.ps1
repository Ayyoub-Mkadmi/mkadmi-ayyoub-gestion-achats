#Requires -RunAsAdministrator
[CmdletBinding()]
param([string]$Instance='DynamicsNAV110',[switch]$InstallAL,[switch]$EnableOData)
$ErrorActionPreference='Stop'
. "$env:ProgramFiles\Microsoft Dynamics NAV\110\Service\NavAdminTool.ps1"
if ($EnableOData) {
    Set-NAVServerConfiguration -ServerInstance $Instance -KeyName ODataServicesEnabled -KeyValue true
    Restart-NAVServerInstance -ServerInstance $Instance
}
if ($InstallAL) {
    $file=(Resolve-Path "$PSScriptRoot\..\.tools\SmartProcure.app").Path
    if (!(Get-NAVAppInfo -ServerInstance $Instance | Where-Object Name -eq SmartProcure)) {
        Publish-NAVApp -ServerInstance $Instance -Path $file -SkipVerification
    }
    Sync-NAVApp -ServerInstance $Instance -Name SmartProcure
    Install-NAVApp -ServerInstance $Instance -Name SmartProcure
}
if (!(Get-NAVWebService -ServerInstance $Instance | Where-Object ServiceName -eq SPRequests)) {
    New-NAVWebService -ServerInstance $Instance -ObjectType Page -ObjectId 50100 -ServiceName SPRequests -Published $true
}
Get-NAVWebService -ServerInstance $Instance | Where-Object ServiceName -eq SPRequests
