# Registration availability only. Never synthesizes the global shortcut.
param([Parameter(Mandatory)][ValidateSet('before','running','recording','restored','after')][string]$Phase)
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_REPOSITORY -cne 'vv3607527-creator/venky-code-qa-runners' -or
    $env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or $env:RUNNER_OS -ne 'Windows' -or
    $env:RUNNER_ARCH -ne 'ARM64' -or $env:PUBLISHING -ne 'false') { throw 'Hosted ARM64 only' }
if ($Phase -eq 'before' -and (Test-Path -LiteralPath (Join-Path $env:APPDATA 'ai.venky.desktop'))) {
    throw 'Expected an unused app profile'
}
if ($Phase -in 'before','after' -and (Get-Process -Name venky -ErrorAction SilentlyContinue)) {
    throw 'Unexpected running application'
}
if (-not ('RunnerHotkey' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class RunnerHotkey {
    [DllImport("user32.dll", SetLastError=true)]
    private static extern bool RegisterHotKey(IntPtr hwnd, int id, uint mods, uint key);
    [DllImport("user32.dll", SetLastError=true)]
    private static extern bool UnregisterHotKey(IntPtr hwnd, int id);
    public static int Test(uint key) {
        const int id = 0x5411;
        // The app uses MOD_NOREPEAT | MOD_CONTROL | MOD_SHIFT.
        if (!RegisterHotKey(IntPtr.Zero, id, 0x4006, key))
            return Marshal.GetLastWin32Error() == 1409 ? 1409 : -1;
        if (!UnregisterHotKey(IntPtr.Zero, id))
            throw new InvalidOperationException("Failed to release the probe registration");
        return 0;
    }
}
'@
}
$control = [RunnerHotkey]::Test(0x86) # F23
$actual = [RunnerHotkey]::Test(0x20)  # Space
$expected = if ($Phase -in 'running','restored') { 1409 } else { 0 }
Write-Host "NATIVE_HOTKEY phase=$Phase control=$control CtrlShiftSpace=$actual expected=$expected"
if ($control -ne 0 -or $actual -ne $expected) { throw "Unexpected registration state at $Phase" }
