# Launch the actual secondary Tauri window from General via scoped UI Automation.
# Never send a key, click a desktop coordinate or alter preferences.
param([System.Diagnostics.Process]$Target, [IntPtr]$Window)
$ErrorActionPreference = 'Stop'
if ($env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or $env:RUNNER_ARCH -ne 'ARM64' -or
    $env:GITHUB_REPOSITORY -cne 'vv3607527-creator/venky-code-qa-runners' -or
    $env:QA_WEBVIEW_PORT -or $env:QA_WINDOWS_KEYBOARD_ARM -ne 'true' -or
    $env:QA_LAUNCHER_COMPARE -ne 'true' -or $env:PUBLISHING -ne 'false') { throw 'Unexpected host' }
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class LauncherWindow {
    delegate bool WindowCallback(IntPtr w, IntPtr context);
    [DllImport("user32.dll")] static extern bool EnumWindows(WindowCallback cb, IntPtr data);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr w, out uint pid);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr w);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr w, StringBuilder name, int n);
    public static IntPtr Find(uint owner) {
        IntPtr hit=IntPtr.Zero;
        EnumWindows((w,data)=>{
            GetWindowThreadProcessId(w,out uint pid);
            if(pid!=owner || !IsWindowVisible(w)) return true;
            var buf=new StringBuilder(128);
            GetWindowText(w,buf,buf.Capacity);
            if(buf.ToString()=="VENKY Code launcher") {hit=w;return false;}
            return true;
        },IntPtr.Zero);
        return hit;
    }
}
'@
function Assert-TestRoot([IntPtr]$Handle) {
    $Target.Refresh()
    if ($Target.HasExited -or $Target.Path -ine (Join-Path $env:RUNNER_TEMP 'VENKY installation test\venky.exe') -or
        $Handle -eq [IntPtr]::Zero -or ![ArmDesktop]::DesktopReady($Handle,$Target.Id,$false)) { throw 'Missing owned window' }
    $node = [Windows.Automation.AutomationElement]::FromHandle($Handle)
    if ($node.Current.ProcessId -ne $Target.Id) { throw 'Unverified automation root' }
    return $node
}
function Find-OwnedControl([IntPtr]$Handle,[string]$Label,[string]$Kind) {
    $query = [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::NameProperty,$Label)
    for ($i=0; $i -lt 12; $i++) {
        $root = Assert-TestRoot $Handle
        $matchesHere = @($root.FindAll([Windows.Automation.TreeScope]::Descendants,$query) | Where-Object {
            $_.Current.ControlType.ProgrammaticName -eq "ControlType.$Kind" -and $_.Current.IsEnabled
        })
        if ($matchesHere.Count -gt 1) { throw "Ambiguous control $Label" }
        if ($matchesHere.Count -eq 1) {
            $item = $matchesHere[0]
            if (!$item.Current.IsOffscreen) { return $item }
            $pattern = $null
            if ($item.TryGetCurrentPattern([Windows.Automation.ScrollItemPattern]::Pattern,[ref]$pattern)) {
                $pattern.ScrollIntoView()
            }
        }
        Start-Sleep -Milliseconds 400
    }
    throw "Control unavailable $Label"
}
function Invoke-OwnedControl([IntPtr]$Handle,[string]$Label) {
    if ($Label -notin 'Settings','Open','Close launcher','Back to the workspace') {throw 'Not a test control'}
    $item = Find-OwnedControl $Handle $Label 'Button'
    $invoke = $item.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern)
    [void](Assert-TestRoot $Handle)
    $invoke.Invoke()
    Write-Host "LAUNCHER invoked $Label"
    Start-Sleep -Milliseconds 600
}
function Measure-TargetQueue([IntPtr]$Handle,[string]$Label) {
    $count=0
    foreach ($i in 1,2,3) {
        [void](Assert-TestRoot $Handle)
        if ([ArmDesktop]::OwnsQueue($Handle,$Target.Id,($i -eq 3))) { $count++ }
        Start-Sleep -Milliseconds 250
    }
    Write-Host "LAUNCHER queue $Label=$count/3"
}
if ($Target.MainWindowHandle -ne $Window -or [LauncherWindow]::Find($Target.Id) -ne [IntPtr]::Zero) {
    throw 'Unexpected initial window'
}
Measure-TargetQueue $Window 'workspace'
Invoke-OwnedControl $Window 'Settings'
[void](Find-OwnedControl $Window 'Back to the workspace' 'Button')
$shortcut = Find-OwnedControl $Window 'Keyboard shortcut' 'Edit'
if ($shortcut.GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).Current.Value -cne 'CommandOrControl+Shift+Space') {
    throw 'Unexpected shortcut'
}
Write-Host 'LAUNCHER default shortcut value verified'
Invoke-OwnedControl $Window 'Open'
$panel = [IntPtr]::Zero
for ($i=0; $i -lt 30 -and $panel -eq [IntPtr]::Zero; $i++) {
    Start-Sleep -Milliseconds 250
    $panel = [LauncherWindow]::Find($Target.Id)
}
if ($panel -eq [IntPtr]::Zero -or $panel -eq $Window) { throw 'No distinct launcher window' }
Write-Host 'LAUNCHER distinct visible native window owned by VENKY Code'
try {
    [void](Find-OwnedControl $panel 'Close launcher' 'Button')
    $prompt = Find-OwnedControl $panel 'New task' 'Edit'
    Write-Host "LAUNCHER local autofocus=$($prompt.Current.HasKeyboardFocus)"
    Measure-TargetQueue $panel 'automatic'
    $prompt.SetFocus()
    Start-Sleep -Milliseconds 450
    Write-Host "LAUNCHER local focus requested=$($prompt.Current.HasKeyboardFocus)"
    Measure-TargetQueue $panel 'requested'
} finally {
    if ([LauncherWindow]::Find($Target.Id) -eq $panel) { Invoke-OwnedControl $panel 'Close launcher' }
}
if ([LauncherWindow]::Find($Target.Id) -ne [IntPtr]::Zero) { throw 'Launcher failed to hide' }
Invoke-OwnedControl $Window 'Back to the workspace'
[void](Find-OwnedControl $Window 'Open project' 'Button')
Measure-TargetQueue $Window 'returned'
Write-Host 'LAUNCHER returned to stock workspace. System keyboard proof remains separate.'
