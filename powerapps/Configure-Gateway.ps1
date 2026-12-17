# Run on the machine where NAV, the standard gateway and the bridge are installed.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$GatewayName,
    [Parameter(Mandatory)][string]$EnvironmentName,
    [string]$MakerModule='Microsoft.PowerApps.PowerShell',
    [switch]$Apply
)
$ErrorActionPreference='Stop'
if ((Get-Service PBIEgwService).Status -ne 'Running') {throw 'Gateway service is stopped'}
$listeners=@(Get-NetTCPConnection -State Listen -LocalPort 5081)
if (!$listeners.Count -or ($listeners | Where-Object LocalAddress -ne '127.0.0.1')) {throw 'Expected only a loopback listener on 5081'}
Import-Module $MakerModule -DisableNameChecking
Add-PowerAppsAccount | Out-Null
$module=Get-Module Microsoft.PowerApps.PowerShell
$envs=@(Get-PowerAppEnvironment | Where-Object EnvironmentName -eq $EnvironmentName)
if ($envs.Count -ne 1) {throw 'Select an accessible environment'}
$gateways=& $module {InvokeApi -Method GET -Route 'https://{powerAppsEndpoint}/providers/Microsoft.PowerApps/gateways?api-version={apiVersion}' -ApiVersion '2016-11-01' -ThrowOnFailure}
if (@($gateways.value | Where-Object {$_.properties.displayName -eq $GatewayName}).Count -ne 1) {throw 'Gateway missing or ambiguous'}
$items=@(Get-PowerAppConnector -EnvironmentName $EnvironmentName -FilterNonCustomConnectors | Where-Object DisplayName -eq 'SmartProcure')
if ($items.Count -ne 1) {throw 'Expected exactly one SmartProcure custom connector'}
$cid=$items[0].ConnectorName
if ($EnvironmentName -notmatch '^[a-zA-Z0-9-]+$' -or $cid -notmatch '^shared_[a-z0-9_-]+$') {throw 'Unexpected identifiers'}
$route="https://{powerAppsEndpoint}/providers/Microsoft.PowerApps/apis/$($cid)?`$filter=environment%20eq%20%27$($EnvironmentName)%27&api-version={apiVersion}"
if ($Apply) {
    $spec=Get-Content "$PSScriptRoot/SmartProcure.swagger.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    $spec.host='localhost:5081'
    $spec.schemes=@('http')
    $spec.info | Add-Member NoteProperty description 'SmartProcure NAV 2018 CRONUS' -Force
    $body=Get-Content "$PSScriptRoot/apiProperties.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    $body.properties | Add-Member NoteProperty openApiDefinition $spec
    $body.properties | Add-Member NoteProperty environment @{name=$EnvironmentName}
    $body.properties | Add-Member NoteProperty backendService @{serviceUrl='http://localhost:5081/'}
    & $module {param($r,$b) InvokeApi -Method PATCH -Route $r -ApiVersion '2016-11-01' -Body $b -ThrowOnFailure} $route $body | Out-Null
}
$current=Get-PowerAppConnector -EnvironmentName $EnvironmentName -ConnectorName $cid
$props=$current.Internal.properties
if ($props.capabilities -notcontains 'gateway' -or $props.backendService.serviceUrl -ne 'http://localhost:5081/' -or $props.connectionParameters.authType.allowedValues.value -notcontains 'basic') {throw 'Unexpected connector settings'}
$matches=@(Get-PowerAppConnection -EnvironmentName $EnvironmentName | Where-Object ConnectorName -eq $cid)
[pscustomobject]@{GatewayVisible=$true;Bridge=$props.backendService.serviceUrl;Connector=$current.DisplayName;Connections=$matches.Count}
