[CmdletBinding()]
param([switch]$WriteDraft)
$ErrorActionPreference='Stop'
$base="http://localhost:7048/DynamicsNAV110/ODataV4/Company('CRONUS%20UK%20Ltd.')/SPRequests"
$soap="http://localhost:7047/DynamicsNAV110/WS/CRONUS%20UK%20Ltd./Page/SPRequests?wsdl"
$wsdl=Invoke-WebRequest -UseBasicParsing -UseDefaultCredentials -Uri $soap
if ($wsdl.Content -notmatch 'sprequests') {throw 'Invalid WSDL'}
$rows=Invoke-RestMethod -UseDefaultCredentials -Uri $base
Write-Output "WSDL OK. OData first page count $($rows.value.Count)"
if (!$WriteDraft) {return}
$data=@{VendorNo='10000';ItemNo='1000';Qty=2;UnitCost=125;Purpose="QA-$([guid]::NewGuid())"}
$draft=Invoke-RestMethod -UseDefaultCredentials -Uri $base -Method Post -ContentType application/json -Body ($data | ConvertTo-Json) -Headers @{Prefer='return=representation'}
if ($draft.RequestId -notmatch '^DA[0-9]{6}$') {throw 'Unexpected number'}
$url="$base('$($draft.RequestId)')"
try {
    if ($draft.Amount -ne 250) {throw 'Unexpected initial amount'}
    Invoke-RestMethod -UseDefaultCredentials -Uri $url -Method Patch -Headers @{'If-Match'=$draft.'@odata.etag'} -ContentType application/json -Body '{"Qty":3}' | Out-Null
    $saved=Invoke-RestMethod -UseDefaultCredentials -Uri $url
    if ($saved.Amount -ne 375 -or $saved.Stage -ne 'Draft') {throw 'Unexpected draft'}
    Write-Output 'POST GET PATCH OK'
} finally {
    $saved=Invoke-RestMethod -UseDefaultCredentials -Uri $url
    if ($saved.Purpose -eq $data.Purpose -and $saved.Stage -eq 'Draft') {
        Invoke-RestMethod -UseDefaultCredentials -Uri $url -Method Delete -Headers @{'If-Match'=$saved.'@odata.etag'}
        Write-Output 'DELETE OK'
    }
}
