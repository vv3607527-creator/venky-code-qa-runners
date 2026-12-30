# Runner-only comparison of a simple owned WinForms control and stock WebView2.
# Do not inspect window titles or desktop contents, or change any session policy.
param([System.Diagnostics.Process]$Target, [IntPtr]$Window)
$ErrorActionPreference = 'Stop'
if ($env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or $env:RUNNER_ARCH -ne 'ARM64' -or
    $env:GITHUB_REPOSITORY -cne 'vv3607527-creator/venky-code-qa-runners' -or
    $env:QA_WEBVIEW_PORT -or $env:QA_WINDOWS_KEYBOARD_ARM -ne 'true' -or
    $env:QA_DESKTOP_COMPARE -ne 'true' -or $env:PUBLISHING -ne 'false') { throw 'Unexpected host' }
function Assert-OwnedInstallation {
    $Target.Refresh()
    if ($Target.HasExited -or !$Target.Responding -or $Target.MainWindowHandle -ne $Window -or
        $Target.Path -ine (Join-Path $env:RUNNER_TEMP 'VENKY installation test\venky.exe') -or
        ![ArmDesktop]::DesktopReady($Window, $Target.Id, $false)) { throw 'Stock window changed' }
}
Assert-OwnedInstallation
Add-Type -AssemblyName System.Windows.Forms
Add-Type -TypeDefinition @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public static class DesktopSample {
    [StructLayout(LayoutKind.Sequential)]
    private struct Rect { public int Left, Top, Right, Bottom; }
    [StructLayout(LayoutKind.Sequential)]
    private struct Point { public int X, Y; }
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr w, out Rect r);
    [DllImport("user32.dll")] static extern IntPtr GetShellWindow();
    [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern IntPtr FindWindow(string type,string title);
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr w);
    [DllImport("user32.dll")] static extern bool IsIconic(IntPtr w);
    [DllImport("user32.dll")] static extern bool IsZoomed(IntPtr w);
    [DllImport("user32.dll")] static extern IntPtr WindowFromPoint(Point p);
    [DllImport("user32.dll")] static extern IntPtr GetAncestor(IntPtr w,uint flag);
    [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr w,StringBuilder cls,int count);
    [DllImport("dwmapi.dll")] static extern int DwmGetWindowAttribute(IntPtr w,int attr,out int n,int bytes);
    [DllImport("user32.dll")] static extern bool ShowWindowAsync(IntPtr w,int mode);
    public static bool Maximized(IntPtr w) { return IsZoomed(w); }
    public static bool RequestSize(IntPtr w,bool large) { return ShowWindowAsync(w,large ? 3 : 9); }
    public static void Report(string label,IntPtr owned) {
        var foreground=GetForegroundWindow();
        var cls=new StringBuilder(96);
        GetClassName(foreground,cls,cls.Capacity);
        var shell=GetShellWindow()!=IntPtr.Zero;
        var tray=FindWindow("Shell_TrayWnd",null)!=IntPtr.Zero;
        var cloak=DwmGetWindowAttribute(owned,14,out int state,4)==0?state:-1;
        if(!GetWindowRect(owned,out Rect area)) throw new InvalidOperationException("Missing window bounds");
        int own=0,front=0;
        for(int i=1;i<=5;i++) for(int j=1;j<=5;j++) {
            var pt = new Point {X=area.Left+i*(area.Right-area.Left)/6,Y=area.Top+j*(area.Bottom-area.Top)/6};
            var root=GetAncestor(WindowFromPoint(pt),2);
            if(root==owned) own++;
            if(root!=IntPtr.Zero && root==foreground) front++;
        }
        Console.WriteLine($"DESKTOP {label} shell={shell} taskbar={tray} frontClass={cls} visible={IsWindowVisible(owned)} minimized={IsIconic(owned)} maximized={IsZoomed(owned)} cloak={cloak} ownHits={own}/25 frontHits={front}/25");
    }
}
'@
function Measure-Queue([string]$Label,[IntPtr]$Handle,[int]$OwnerId) {
    $n = 0
    foreach ($sample in 1,2,3) {
        [System.Windows.Forms.Application]::DoEvents()
        Start-Sleep -Milliseconds 250
        if (![ArmDesktop]::DesktopReady($Handle,$OwnerId,$false)) { throw 'Lost desktop ownership' }
        if ([ArmDesktop]::OwnsQueue($Handle,$OwnerId,($sample -eq 3))) { $n++ }
    }
    [DesktopSample]::Report($Label,$Handle)
    Write-Host "QUEUE $Label owned=$n/3"
}
Measure-Queue 'app-before' $Window $Target.Id
$control = [System.Windows.Forms.Form]::new()
try {
    $control.StartPosition = 'CenterScreen'
    $control.Text = 'Disposable QA control'
    $field = [System.Windows.Forms.TextBox]::new()
    $control.Controls.Add($field)
    $control.Show()
    $control.Activate()
    $localFocus = $field.Focus()
    Write-Host "CONTROL textboxLocalFocus=$localFocus"
    Measure-Queue 'winforms' $control.Handle $PID
} finally {
    $control.Dispose()
}
Assert-OwnedInstallation
$initial = [DesktopSample]::Maximized($Window)
try {
    if (![DesktopSample]::RequestSize($Window, !$initial)) { throw 'No state change request' }
    Start-Sleep -Milliseconds 700
    Measure-Queue 'app-resized' $Window $Target.Id
} finally {
    Assert-OwnedInstallation
    [void][DesktopSample]::RequestSize($Window, $initial)
}
Start-Sleep -Milliseconds 700
Assert-OwnedInstallation
if ([DesktopSample]::Maximized($Window) -ne $initial) { throw 'Did not restore stock window state' }
# Only ask an accessible, enabled control inside the verified main window for local focus.
try {
    Add-Type -AssemblyName UIAutomationClient
    Add-Type -AssemblyName UIAutomationTypes
    $root = [Windows.Automation.AutomationElement]::FromHandle($Window)
    if ($root.Current.ProcessId -ne $Target.Id) { throw 'Unverified automation root' }
    $focused = $false
    foreach ($name in 'Open project','Open a project') {
        $condition = [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::NameProperty,$name)
        $element = $root.FindFirst([Windows.Automation.TreeScope]::Descendants,$condition)
        if ($element -and $element.Current.IsKeyboardFocusable -and $element.Current.IsEnabled -and !$element.Current.IsOffscreen) {
            Assert-OwnedInstallation
            $element.SetFocus()
            Start-Sleep -Milliseconds 500
            $focused = $element.Current.HasKeyboardFocus
            break
        }
    }
    Write-Host "CONTROL stockElementLocalFocus=$focused"
} catch { Write-Host "CONTROL local accessibility focus unavailable $($_.Exception.GetType().Name)" }
Assert-OwnedInstallation
Measure-Queue 'app-restored' $Window $Target.Id
# Continue through the existing foreground and per-keystroke guards.
