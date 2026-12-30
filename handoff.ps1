# Ask only the owned application to activate its existing main window.
# This is loaded after the original ARM64 desktop readiness checks.
if ($env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or $env:GITHUB_REPOSITORY -ne 'vv3607527-creator/venky-code-qa-runners' -or
    $env:QA_WINDOWS_KEYBOARD_ARM -ne 'true' -or $env:QA_WEBVIEW_PORT -or $env:RUNNER_ARCH -ne 'ARM64') {
    throw 'Expected the stock ARM64 build on a disposable host'
}
$ownedExe = Join-Path $env:RUNNER_TEMP 'VENKY installation test\venky.exe'
$Application.Refresh()
if ($Application.HasExited -or $Application.Path -ine $ownedExe -or $Application.MainWindowHandle -ne $hwnd) {
    throw 'Could not confirm the original installation and window'
}
$initialOwner = [ArmDesktop]::OwnsQueue($hwnd, $Application.Id, $true)
Write-Output "HANDOFF before=$initialOwner"
$second = Start-Process -FilePath $ownedExe -PassThru
if (!$second.WaitForExit(15000) -or $second.ExitCode -ne 0) { throw 'Second launch did not exit successfully' }
$consecutive = 0
for ($index = 1; $index -le 12; $index++) {
    Start-Sleep -Milliseconds 500
    $Application.Refresh()
    $instances = @(Get-Process -Name venky -ErrorAction SilentlyContinue)
    if ($instances.Count -ne 1 -or $instances[0].Id -ne $Application.Id -or
        $Application.HasExited -or !$Application.Responding -or $Application.MainWindowHandle -ne $hwnd -or
        $Application.Path -ine $ownedExe) { throw 'Single-instance handoff changed the target' }
    if (![ArmDesktop]::DesktopReady($hwnd, $Application.Id, $false)) { throw 'Input desktop changed' }
    $owned = [ArmDesktop]::OwnsQueue($hwnd, $Application.Id, ($index -in 1,6,12))
    if ($owned) { $consecutive++ } else { $consecutive = 0 }
    if ($consecutive -eq 3) { break }
}
Write-Output "HANDOFF one responsive original PID and HWND, secondary exited, consecutive queue samples=$consecutive"
# Original foreground, hit-test, ownership and per-input checks follow.
if ($env:QA_DESKTOP_COMPARE -eq 'true') {
    & "$PSScriptRoot/focus.ps1" -Target $Application -Window $hwnd
}
if ($env:QA_LAUNCHER_COMPARE -eq 'true') {
    & "$PSScriptRoot/launcher.ps1" -Target $Application -Window $hwnd
}
