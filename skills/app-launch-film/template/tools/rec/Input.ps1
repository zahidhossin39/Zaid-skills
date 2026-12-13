# Win32 input helpers for recording real Sky Shot footage. Dot-source: . tools/rec/Input.ps1
# All coordinates are physical pixels (DPI-aware). Never starts the app: it presses the running
# instance's own hotkeys (owner's binding: Alt+S capture, PrintScreen text grab).
Add-Type -ReferencedAssemblies System.Windows.Forms -TypeDefinition @"
using System; using System.Runtime.InteropServices; using System.Threading;
public static class R {
  [DllImport("user32.dll")] public static extern IntPtr SetProcessDpiAwarenessContext(IntPtr v);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT p);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, int x, int y, int d, UIntPtr e);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint f, UIntPtr e);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int cx, int cy, uint f);
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
  // Eased (smoothstep) human-like move over ms milliseconds.
  public static void Move(int x1, int y1, int ms) {
    POINT p; GetCursorPos(out p); int x0 = p.X, y0 = p.Y; int n = Math.Max(1, ms / 8);
    for (int i = 1; i <= n; i++) { double t = (double)i / n; double e = t * t * (3 - 2 * t);
      SetCursorPos((int)Math.Round(x0 + (x1 - x0) * e), (int)Math.Round(y0 + (y1 - y0) * e)); Thread.Sleep(8); }
  }
  public static void Down() { mouse_event(2, 0, 0, 0, UIntPtr.Zero); }
  public static void Up() { mouse_event(4, 0, 0, 0, UIntPtr.Zero); }
  public static void Click() { Down(); Thread.Sleep(60); Up(); }
  public static void Wheel(int notches) { mouse_event(0x800, 0, 0, -120 * notches, UIntPtr.Zero); }
  public static void Drag(int x0, int y0, int x1, int y1, int ms) { Move(x0, y0, 250); Thread.Sleep(120); Down(); Thread.Sleep(80); Move(x1, y1, ms); Thread.Sleep(120); Up(); }
  public static void Key(byte vk) { keybd_event(vk, 0, 0, UIntPtr.Zero); Thread.Sleep(40); keybd_event(vk, 0, 2, UIntPtr.Zero); }
  // Extended key with its scan code (PrintScreen needs this for a global hotkey to see it).
  public static void KeyX(byte vk, byte scan) { keybd_event(vk, scan, 1, UIntPtr.Zero); Thread.Sleep(40); keybd_event(vk, scan, 3, UIntPtr.Zero); }
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  // Cursor logger: samples the cursor every ~8 ms on its own thread (t in ms since Log start).
  static System.Collections.Generic.List<string> log = new System.Collections.Generic.List<string>();
  static volatile bool logging; static System.Diagnostics.Stopwatch sw = new System.Diagnostics.Stopwatch();
  public static long Now() { return sw.ElapsedMilliseconds; }
  public static void LogStart() { log.Clear(); sw.Restart(); logging = true;
    new Thread(() => { while (logging) { POINT p; GetCursorPos(out p); lock (log) log.Add(sw.ElapsedMilliseconds + "," + p.X + "," + p.Y); Thread.Sleep(8); } }) { IsBackground = true }.Start(); }
  public static void Mark(string s) { lock (log) log.Add(sw.ElapsedMilliseconds + ",#" + s); }
  public static string[] LogStop() { logging = false; Thread.Sleep(30); lock (log) return log.ToArray(); }
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECTW r);
  [StructLayout(LayoutKind.Sequential)] public struct RECTW { public int L, T, R, B; }
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  // True when a visible window of process pid covers at least w x h (the capture overlay).
  public static bool BigVisible(uint pid, int w, int h) {
    bool found = false;
    EnumWindows((hw, l) => { uint p; GetWindowThreadProcessId(hw, out p);
      if (p == pid && IsWindowVisible(hw)) { RECTW r; GetWindowRect(hw, out r); if (r.R - r.L >= w && r.B - r.T >= h) found = true; }
      return true; }, IntPtr.Zero);
    return found;
  }
  public static void Combo(byte[] mods, byte vk) { foreach (var m in mods) keybd_event(m, 0, 0, UIntPtr.Zero); Thread.Sleep(30); Key(vk); Thread.Sleep(30); for (int i = mods.Length - 1; i >= 0; i--) keybd_event(mods[i], 0, 2, UIntPtr.Zero); }
}
"@
[R]::SetProcessDpiAwarenessContext([IntPtr]-4) | Out-Null
Add-Type -AssemblyName System.Windows.Forms
$VK = @{ CTRL = 0x11; SHIFT = 0x10; ALT = 0x12; ESC = 0x1B; ENTER = 0x0D; PRTSC = 0x2C; SPACE = 0x20; K = 0x4B; L = 0x4C; S = 0x53; V = 0x56; C = 0x43 }
function Send-Text([string]$s, [int]$msPerChar = 55) {
  # Types like a person: SendKeys one char at a time, escaping SendKeys specials.
  foreach ($ch in $s.ToCharArray()) {
    $k = [string]$ch
    if ('+^%~(){}[]'.Contains($k)) { $k = '{' + $k + '}' }
    [System.Windows.Forms.SendKeys]::SendWait($k)
    Start-Sleep -Milliseconds ($msPerChar + (Get-Random -Minimum -20 -Maximum 35))
  }
}
$SkyPid = [uint32](Get-Process screenshot-app | Select-Object -First 1).Id
function Wait-Overlay([int]$ms = 1500) {
  # Waits for Sky Shot's full-screen overlay; never drag on the live desktop without it.
  $sw = [Diagnostics.Stopwatch]::StartNew()
  while ($sw.ElapsedMilliseconds -lt $ms) { if ([R]::BigVisible($SkyPid, 1800, 1000)) { return $true }; Start-Sleep -Milliseconds 30 }
  return $false
}
function Close-Overlay {
  # A capture overlay left open (even behind our topmost windows) makes Wait-Overlay lie. Close it with Esc.
  for ($i = 0; $i -lt 8 -and [R]::BigVisible($SkyPid, 1800, 1000); $i++) {
    $h = [IntPtr]::Zero
    [R]::EnumWindows({ param($hw, $l) $p = [uint32]0; [R]::GetWindowThreadProcessId($hw, [ref]$p) | Out-Null
      if ($p -eq $SkyPid -and [R]::IsWindowVisible($hw)) { $r = New-Object R+RECTW; [R]::GetWindowRect($hw, [ref]$r) | Out-Null
        if ($r.R - $r.L -ge 1800) { $script:ovl = $hw; return $false } }; return $true }, [IntPtr]::Zero) | Out-Null
    if ($script:ovl) { [R]::SetForegroundWindow($script:ovl) | Out-Null; Start-Sleep -Milliseconds 200 }
    $fg = [R]::GetForegroundWindow(); $fp = [uint32]0; [R]::GetWindowThreadProcessId($fg, [ref]$fp) | Out-Null
    if ($fp -eq $SkyPid) { [R]::Key(0x1B) }
    Start-Sleep -Milliseconds 400
  }
  return -not [R]::BigVisible($SkyPid, 1800, 1000)
}
function Open-TextGrab { [R]::KeyX(0x2C, 0x37); return (Wait-Overlay) }
function Open-Capture { [R]::Combo(@(0x12), 0x53); return (Wait-Overlay) }
function Assert-Mine {
  # Abort the take if the foreground window isn't one of ours (the user may be using the PC).
  $fg = [R]::GetForegroundWindow(); $fpid = [uint32]0; [R]::GetWindowThreadProcessId($fg, [ref]$fpid) | Out-Null
  $name = (Get-Process -Id $fpid -ErrorAction SilentlyContinue).ProcessName
  if ($name -notin @('chrome', 'WindowsTerminal', 'screenshot-app', 'OpenConsole')) { throw "ABORT: foreground is '$name', not a recording window" }
}
function Start-Rec([string]$out, [double]$seconds) {
  # Desktop Duplication capture of the primary monitor at 30 fps, near-lossless, no cursor (drawn later).
  $a = "-hide_banner -loglevel error -y -f lavfi -i ddagrab=output_idx=0:framerate=30:draw_mouse=0,hwdownload,format=bgra -t $seconds -c:v libx264 -preset veryfast -crf 10 -pix_fmt yuv444p `"$out`""
  Start-Process ffmpeg -ArgumentList $a -WindowStyle Hidden -PassThru
}
