#Requires -RunAsAdministrator
param([string]$Instance='DynamicsNAV110',[switch]$SingleUserDemo,[switch]$Extension)
$ErrorActionPreference='Stop'
. "$env:ProgramFiles\Microsoft Dynamics NAV\110\Service\NavAdminTool.ps1" | Out-Null
if ($SingleUserDemo) {
    $file=(Resolve-Path "$PSScriptRoot\..\.tools\SPDemo.app").Path
    if (!(Get-NAVAppInfo -ServerInstance $Instance | Where-Object Name -eq 'SP Demo')) {
        Publish-NAVApp -ServerInstance $Instance -Path $file -SkipVerification
    }
    Sync-NAVTenant -ServerInstance $Instance -Mode Sync -Force
    Sync-NAVApp -ServerInstance $Instance -Name 'SP Demo' -Force
    if (!(Get-NAVAppInfo -ServerInstance $Instance -Tenant default | Where-Object Name -eq 'SP Demo')) {
        Install-NAVApp -ServerInstance $Instance -Name 'SP Demo'
    }
}
if ($Extension) {
    $file=(Resolve-Path "$PSScriptRoot\..\.tools\SPAccess.app").Path
    if (!(Get-NAVAppInfo -ServerInstance $Instance | Where-Object Name -eq "SP Access")) {
        Publish-NAVApp -ServerInstance $Instance -Path $file -SkipVerification
    }
    Sync-NAVTenant -ServerInstance $Instance -Mode Sync -Force
    Sync-NAVApp -ServerInstance $Instance -Name "SP Access" -Force
    Install-NAVApp -ServerInstance $Instance -Name "SP Access"
    return
}
$existing=Get-NAVServerPermissionSet -ServerInstance $Instance
foreach ($row in Import-Csv "$PSScriptRoot\permissions.csv") {
    $id=$row.Role
    if ($existing | Where-Object {$_.'Role ID' -eq $id -or $_.PermissionSetId -eq $id -or $_.RoleId -eq $id}) {continue}
    New-NAVServerPermissionSet -ServerInstance $Instance -PermissionSetId $id -PermissionSetName "SmartProcure $id"
    foreach($prop in $row.PSObject.Properties) {
        if (!$prop.Value -or $prop.Name -notmatch '^(TableData|Page|Codeunit|Report)([0-9]+)$') {continue}
        $argsMap=@{ServerInstance=$Instance;PermissionSetId=$id;ObjectType=$Matches[1];ObjectId=[int]$Matches[2]}
        if ($argsMap.ObjectType -eq 'TableData') {
            New-NAVServerPermission -ServerInstance $Instance -PermissionSetId $id -ObjectType Table -ObjectId $argsMap.ObjectId -Execute Yes
        }
        foreach($word in 'Read','Insert','Modify','Delete','Execute') {
            $symbol=if ($word -eq 'Execute') {'X'} else {$word.Substring(0,1)}
            if ($prop.Value.Contains($symbol)) {$argsMap[$word]='Yes'}
        }
        New-NAVServerPermission @argsMap
    }
    Write-Output "Created $id"
}

