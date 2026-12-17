# Run in a separate Windows PowerShell STA process. Never output the password.
param([switch]$StopOnly)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$log='.tools/employee-check.log'
$stage='startup'
try {
    Add-Type -AssemblyName System.Windows.Forms,System.Drawing
    'Starting' | Set-Content $log
    function Get-BridgeListener {
        $listener=Get-NetTCPConnection -LocalPort 5081 -State Listen -ErrorAction SilentlyContinue
        if (!$listener) {return}
        $proc=Get-CimInstance Win32_Process -Filter "ProcessId=$($listener.OwningProcess)"
        if ($listener.LocalAddress -ne '127.0.0.1' -or $proc.Name -ne 'python.exe' -or
            $proc.ParentProcessId -ne [int](Get-Content .tools/bridge-pid.txt) -or
            $proc.CommandLine -notmatch 'bridge/api\.py"?$') {throw 'Unexpected listener'}
        return $proc
    }
    $old=Get-BridgeListener
    if ($old) {Stop-Process -Id $old.ProcessId; Start-Sleep -Seconds 1}
    if ($StopOnly) {
        'Stopped' | Set-Content $log
        return
    }
    $stage='launch'
    $bytes=New-Object byte[] 32
    [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    $secret=[Convert]::ToBase64String($bytes).TrimEnd('=').Replace('+','-').Replace('/','_')
    $env:SP_DEMO_DIGEST=([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($secret)))).Replace('-','').ToLowerInvariant()
    $expires=(Get-Date).AddHours(2)
    try {
        $worker=Start-Process powershell.exe -WindowStyle Hidden -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File .\bridge\Start-Demo.ps1' -WorkingDirectory $PWD.Path -PassThru -RedirectStandardOutput .tools/bridge-run.log -RedirectStandardError .tools/bridge-errors.log
        $worker.Id | Set-Content .tools/bridge-pid.txt
    } finally {Remove-Item Env:SP_DEMO_DIGEST}
    $stage='listener'
    for ($i=0;$i -lt 15;$i++) {
        Start-Sleep -Seconds 1
        if ($worker.HasExited) {throw 'Stopped'}
        if (Get-BridgeListener) {break}
    }
    if ($i -eq 15) {throw 'Timeout'}
    $stage='browse'
    $encoded=[Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("SP-DEMO:$secret"))
    $result=Invoke-RestMethod -Uri http://127.0.0.1:5081/requests -Headers @{Authorization="Basic $encoded"} -MaximumRedirection 0 -TimeoutSec 12
    $stage='ownership'
    if ($result.Role -ne 'Employee' -or $result.Login -ne [Security.Principal.WindowsIdentity]::GetCurrent().Name -or
        ($result.Rows | Where-Object OwnerId -ne $result.Login)) {throw 'Scope'}
    $stage='window'
    $form=New-Object Windows.Forms.Form
    $form.Text='SmartProcure | CRONUS'
    $form.TopMost=$true
    $form.StartPosition='CenterScreen'
    $form.ClientSize=New-Object Drawing.Size(430,130)
    $label=New-Object Windows.Forms.Label
    $label.SetBounds(20,15,390,42)
    $label.Text="Power Apps   |   Basic   |   SP-DEMO   |   Employee only" + [Environment]::NewLine + "Expires at $($expires.ToString('HH:mm')) local time. Keep private."
    $button=New-Object Windows.Forms.Button
    $button.SetBounds(20,62,390,45)
    $button.Text='Copy temporary password'
    $button.Add_Click({
        try {[Windows.Forms.Clipboard]::SetText($secret); $button.Text='Copied. Paste into Power Apps and clear clipboard.'}
        catch {$button.Text='Clipboard busy. Click to retry.'}
    })
    $form.Controls.AddRange(@($label,$button))
    $timer=New-Object Windows.Forms.Timer
    $timer.Interval=3000
    $timer.Add_Tick({if ((Get-Date) -ge $expires -or $worker.HasExited) {$form.Close()}})
    $timer.Start()
    $form.Add_Shown({"Browse OK Employee scope OK DA000002=$($result.Rows.RequestId -contains 'DA000002') expires $($expires.ToString('HH:mm'))" | Set-Content $log})
    [void]$form.ShowDialog()
    $timer.Dispose()
    $form.Dispose()
} catch {
    "Failed at $stage line $($_.InvocationInfo.ScriptLineNumber) $($_.Exception.GetType().Name)" | Set-Content $log
    exit 1
}
