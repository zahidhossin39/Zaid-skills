# v6 takes: real YouTube (our own unlisted uploads), Notepad, the colour picker, Explorer. PowerShell, project root:
#   .\tools\rec\Takes6.ps1 -Take <name> [-Url <youtube link>] [-Box x0,y0,x1,y1] [-At <s>] [-Keys k,t,0]
# Probe takes (no recording, one frame to footage/raw/<take>.png): yt-open, keys, np-open, look
# Recorded takes (footage/raw/<take>.mp4 + .cursor.csv): recipe, retype, tut, colour, notes, explorer
# Same rules as Takes.ps1 (see memory real-screen-recording): every input checks the foreground window first,
# never drag before the overlay is confirmed, our windows cover the screen so nothing private is filmed.
param([Parameter(Mandatory)][string]$Take, [string]$Url = '', [int[]]$Box = @(), [double]$At = 6.3, [string]$Keys = '')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$root = Split-Path (Split-Path $PSScriptRoot)
. "$PSScriptRoot\Input.ps1"; . "$PSScriptRoot\Terminal.ps1"
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class W6 { [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; } }
"@
$base = 'http://127.0.0.1:8765/footage/pages/'
$raw = Join-Path $root 'footage\raw'
$chrome = "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
$props = Join-Path $root 'footage\props'
New-Item -ItemType Directory -Force $raw | Out-Null
$CaptureCombo = @(0x12)   # owner's capture hotkey: Alt+S

function Assert-Mine {
  # Abort if the foreground window isn't one of ours (the user may be using the PC).
  $fg = [R]::GetForegroundWindow(); $fpid = [uint32]0; [R]::GetWindowThreadProcessId($fg, [ref]$fpid) | Out-Null
  $name = (Get-Process -Id $fpid -ErrorAction SilentlyContinue).ProcessName
  if ($name -notin @('chrome', 'WindowsTerminal', 'screenshot-app', 'OpenConsole', 'Notepad', 'explorer')) { throw "ABORT: foreground is '$name', not a recording window" }
}
function Open-Capture { [R]::Combo($CaptureCombo, 0x53); return (Wait-Overlay) }
function Frame([string]$name) { & ffmpeg -hide_banner -loglevel error -y -f lavfi -i "ddagrab=output_idx=0:framerate=5:draw_mouse=0,hwdownload,format=bgra" -frames:v 1 "$raw\$name.png" }
function Rec([string]$name, [double]$secs, [scriptblock]$body) {
  [R]::LogStart(); $ff = Start-Rec "$raw\$name.mp4" $secs; [R]::Mark('rec-start')
  try { & $body } finally { $ff.WaitForExit(); [IO.File]::WriteAllLines("$raw\$name.cursor.csv", [R]::LogStop()) }
}
function Win-Of([string]$proc, [string]$like) {
  Get-Process $proc -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -like $like } | Select-Object -First 1
}
function Front($h) {
  # Raise our window above the rest (topmost) and give it focus; never click blind to do it.
  [R]::SetWindowPos($h, [IntPtr]-1, 0, 0, 0, 0, 0x0043) | Out-Null
  [R]::SetForegroundWindow($h) | Out-Null; Start-Sleep -Milliseconds 200
  if ([R]::GetForegroundWindow() -ne $h) { throw "could not focus window $h" }
  Assert-Mine
}
function Open-App([string]$name, [string]$fullUrl, [int]$X, [int]$Y, [int]$Wd, [int]$Ht) {
  # App-mode Chrome (no address bar, so the unlisted link never shows) on a throwaway signed-out profile.
  $prof = "$env:TEMP\skyshot-rec\chrome-$name"
  Start-Process $chrome -ArgumentList "--user-data-dir=`"$prof`"", '--no-first-run', '--no-default-browser-check', '--disable-features=Translate', '--force-device-scale-factor=1', '--autoplay-policy=no-user-gesture-required', "--window-position=$X,$Y", "--window-size=$Wd,$Ht", "--app=$fullUrl"
  $win = $null
  for ($i = 0; $i -lt 80 -and -not $win; $i++) {
    Start-Sleep -Milliseconds 250
    $win = Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like "*$prof*" } |
      ForEach-Object { Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue } | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
  }
  if (-not $win) { throw "window $name did not open" }
  $h = $win.MainWindowHandle
  [R]::SetWindowPos($h, [IntPtr]-1, $X, $Y, $Wd, $Ht, 0x0040) | Out-Null
  return $h
}
function Close-Ours { Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*skyshot-rec\chrome-*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue } }
function Yt { Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*skyshot-rec\chrome-yt*' } |
  ForEach-Object { Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue } | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1 }
function Np([string]$like = '*recipe*') { Win-Of 'Notepad' $like }
function Open-Notepad([string]$file, [int]$X, [int]$Y, [int]$Wd, [int]$Ht, [int]$zoom = 3) {
  Start-Process notepad.exe -ArgumentList "`"$file`""
  $leaf = [IO.Path]::GetFileNameWithoutExtension($file); $w = $null
  for ($i = 0; $i -lt 40 -and -not $w; $i++) { Start-Sleep -Milliseconds 250; $w = Np "*$leaf*" }
  if (-not $w) { throw 'Notepad did not open' }
  [R]::SetWindowPos($w.MainWindowHandle, [IntPtr]-1, $X, $Y, $Wd, $Ht, 0x0040) | Out-Null
  Front $w.MainWindowHandle
  for ($i = 0; $i -lt $zoom; $i++) { Assert-Mine; [R]::Combo(@(0x11), 0xBB); Start-Sleep -Milliseconds 120 }   # Ctrl+= zoom in
  return $w.MainWindowHandle
}
function Copy-All {
  Start-Sleep -Milliseconds 1000; Frame 'btn'
  $b = (& python (Join-Path $PSScriptRoot 'find_button.py') (Join-Path $raw 'btn.png'))
  if ($b -notmatch '^\d+,\d+$') { throw "Copy all button not found ($b)" }
  $x, $y = $b.Split(',') | ForEach-Object { [int]$_ }
  Assert-Mine; [R]::Move($x - 10, $y, 420); Start-Sleep -Milliseconds 150; [R]::Click(); [R]::Mark('copy-all')
}
function Grab([int[]]$b, [string]$key) {
  if (-not (Close-Overlay)) { throw 'a stale overlay would not close' }
  Assert-Mine
  if (-not (Open-Capture)) { throw 'overlay did not open' }
  [R]::Mark('overlay'); Start-Sleep -Milliseconds 350
  [R]::Drag($b[0], $b[1], $b[2], $b[3], 520); [R]::Mark('dragged'); Start-Sleep -Milliseconds 380
  if ($key) { [R]::Key([byte][char]$key); [R]::Mark("key-$key") }
}
function Esc2 { Assert-Mine; [R]::Key($VK.ESC); Start-Sleep -Milliseconds 220; Assert-Mine; [R]::Key($VK.ESC); [R]::Mark('esc'); Start-Sleep -Milliseconds 300 }
function Need-Box { if ($Box.Count -ne 4) { throw "pass -Box x0,y0,x1,y1 (screen px; read them off the probe frame)" } }

$shop = Join-Path $props 'recipe.txt'
switch ($Take) {
  'yt-open' {
    # Opens the uploaded video maximized; read footage/raw/yt-open.png before anything else (consent page? autoplay?).
    if (-not $Url) { throw 'pass -Url' }
    Close-Overlay | Out-Null; Close-Ours
    $h = Open-App 'yt' $Url -8 0 1936 1048; Start-Sleep -Milliseconds 400; [W6]::ShowWindow($h, 3) | Out-Null
    Start-Sleep 8; Frame 'yt-open'; 'frame: footage/raw/yt-open.png'
  }
  'keys' {
    # YouTube keyboard shortcuts on our window (k play/pause, t theater, 0 start), then a frame.
    $y = Yt; if (-not $y) { throw 'YouTube window not open' }
    Front $y.MainWindowHandle
    foreach ($k in $Keys.Split(',')) { Assert-Mine; [R]::Key([byte][char]$k.ToUpper()); Start-Sleep -Milliseconds 500 }
    Start-Sleep -Milliseconds 600; Frame 'keys'; 'frame: footage/raw/keys.png'
  }
  'np-open' {
    # The paste target for the recipe: an empty shopping.txt in Notepad on the right half, behind YouTube.
    Set-Content -Path $shop -Value '' -NoNewline -Encoding utf8
    $h = Open-Notepad $shop 1000 150 900 760
    [R]::SetWindowPos($h, [IntPtr]-2, 0, 0, 0, 0, 0x0013) | Out-Null   # not topmost any more
    $y = Yt; if ($y) { Front $y.MainWindowHandle }
    Frame 'np-open'; 'frame: footage/raw/np-open.png'
  }
  'look' { Frame 'look'; 'frame: footage/raw/look.png' }
  'hold' { Rec $Keys $At { Start-Sleep -Milliseconds 100 }; "recorded footage/raw/$Keys.mp4" }   # hands-off continuation: -Keys <name> -At <seconds>
  'click' {
    # One click on our YouTube window at -Box x,y (e.g. an ad's Skip button), then a frame.
    $y = Yt; if (-not $y) { throw 'YouTube window not open' }
    Front $y.MainWindowHandle; [R]::Move($Box[0], $Box[1], 300); Start-Sleep -Milliseconds 150; Assert-Mine; [R]::Click()
    Start-Sleep -Milliseconds 1500; [R]::Move(1500, 960, 300); Start-Sleep -Milliseconds 1200; Frame 'keys'; 'frame: footage/raw/keys.png'
  }
  'recipe' {
    # The hook and the fix in one take: the video plays, gets paused on the ingredients, a drag selects nothing;
    # then Sky Shot: capture, drag the list, T, Copy all, and paste into Notepad. -Box = the ingredients card.
    Need-Box
    $y = Yt; $n = Np; if (-not $y -or -not $n) { throw 'open YouTube (yt-open) and Notepad (np-open) first' }
    Front $n.MainWindowHandle; [R]::Move(1400, 500, 200); [R]::Click(); Start-Sleep -Milliseconds 150
    Assert-Mine; [R]::Combo(@(0x11), 0x41); [R]::Key(0x2E)   # empty Notepad (Ctrl+A, Delete) before the take
    [R]::SetWindowPos($n.MainWindowHandle, [IntPtr]-2, 0, 0, 0, 0, 0x0013) | Out-Null
    Front $y.MainWindowHandle; Set-Clipboard -Value ' '
    $cx = [int](($Box[0] + $Box[2]) / 2); $cy = [int](($Box[1] + $Box[3]) / 2)
    [R]::Move(700, 520, 200)
    Rec 'recipe' 32 {
      Start-Sleep -Milliseconds 700; Assert-Mine
      [R]::Key([byte][char]'K'); [R]::Mark('play')
      Start-Sleep -Milliseconds ([int]($At * 1000)); Assert-Mine
      [R]::Key([byte][char]'K'); [R]::Mark('pause')
      Start-Sleep -Milliseconds 500
      [R]::Drag($Box[0] + 30, $Box[1] + 120, $Box[2] - 60, $Box[3] - 40, 900); [R]::Mark('try-select')   # nothing selects
      Start-Sleep -Milliseconds 120; Assert-Mine; [R]::Key([byte][char]'K'); [R]::Mark('repause')   # the drag's mouse-up counts as a click on YouTube
      [R]::Move(1500, 960, 450); Start-Sleep -Milliseconds 1700   # off the player: its controls fade, so the capture is clean
      Grab $Box 'T'
      Copy-All; Start-Sleep -Milliseconds 600
      Esc2
      $txt = (Get-Clipboard -Raw); [R]::Mark("clip=" + ($txt -replace "`r?`n", ' | '))
      Front $n.MainWindowHandle
      [R]::Move(1300, 500, 450); [R]::Click(); Start-Sleep -Milliseconds 300; Assert-Mine
      [R]::Combo(@(0x11), $VK.V); [R]::Mark('paste'); Start-Sleep -Milliseconds 1500
    }
    "clipboard: $(Get-Clipboard -Raw)"
  }
  'retype' {
    # The old way: typing the list by hand into the same Notepad, with the typo the film points at.
    $n = Np; if (-not $n) { throw 'open Notepad (np-open) first' }
    Front $n.MainWindowHandle; [R]::Move(1300, 500, 300); [R]::Click(); Start-Sleep -Milliseconds 200
    Assert-Mine; [R]::Combo(@(0x11), 0x41); [R]::Key(0x2E)   # Ctrl+A, Delete: start empty
    $lines = @('Boil 11 lb of spaghetti in a large pot of salted water')   # the typo the film points at (a doubled digit: Notepad autocorrects misspellings)
    Rec 'retype' 14 {
      Start-Sleep -Milliseconds 600
      foreach ($l in $lines) { Assert-Mine; Send-Text $l 110; [R]::Mark("typed=$l") }
      Start-Sleep -Milliseconds 250; Assert-Mine; [R]::Key($VK.ESC); [R]::Mark('dismiss')   # Notepad's word suggestions covered the line
      Start-Sleep -Milliseconds 1200
    }
  }
  'tut' {
    # The coding tutorial on YouTube: pause on the command, grab it, paste it into a real terminal, it runs.
    Need-Box
    $y = Yt; if (-not $y) { throw 'open the tutorial with yt-open first' }
    Close-Term 'VIEWER'
    $run = "$env:TEMP\skyshot-rec\run"; if (Test-Path $run) { Remove-Item -Recurse -Force $run }; New-Item -ItemType Directory -Force $run | Out-Null
    $env:GIT_TERMINAL_PROMPT = '0'
    $t = Open-Term -Title VIEWER -X 980 -Y 90 -W 920 -H 400 -Dir $run   # top right: clear of the banner, over the presenter
    $tm = Win-Of 'WindowsTerminal' 'VIEWER'
    Start-Sleep -Milliseconds 900; [R]::SetWindowPos($tm.MainWindowHandle, [IntPtr]-1, 980, 90, 920, 400, 0x0040) | Out-Null   # Terminal resizes itself after launch: place it again
    Front $y.MainWindowHandle; [R]::SetWindowPos($tm.MainWindowHandle, [IntPtr]-1, 0, 0, 0, 0, 0x0013) | Out-Null
    Set-Clipboard -Value ' '; [R]::Move(700, 420, 200)
    Rec 'tut' 22 {
      Start-Sleep -Milliseconds 700; Assert-Mine
      [R]::Key([byte][char]'K'); [R]::Mark('play')
      Start-Sleep -Milliseconds ([int]($At * 1000)); Assert-Mine
      [R]::Key([byte][char]'K'); [R]::Mark('pause')
      [R]::Move(1500, 960, 450); Start-Sleep -Milliseconds 1500   # off the player: its controls fade before the capture
      Grab $Box 'T'
      Copy-All; Start-Sleep -Milliseconds 600
      Esc2
      $txt = (Get-Clipboard -Raw).Trim(); [R]::Mark("clip=$txt")
      if ($txt -notlike 'npm create vite@latest*') { throw "OCR got '$txt'" }
      Front $tm.MainWindowHandle
      [R]::Move(1440, 400, 450); [R]::Click(); Start-Sleep -Milliseconds 350; Assert-Mine
      [R]::Combo(@(0x11), $VK.V); [R]::Mark('paste'); Start-Sleep -Milliseconds 600
      Assert-Mine; [R]::Key($VK.ENTER); [R]::Mark('enter')
    }
  }
  'colour' {
    # The colour picker (I) on the cabin site's "Check dates" button, then the hex pasted into Notepad.
    Close-Overlay | Out-Null; Close-Ours
    $h = Open-App 'site' ($base + 'site.html') -11 0 1942 1091; Start-Sleep 2
    $o = New-Object W6+POINT; [W6]::ClientToScreen($h, [ref]$o) | Out-Null; $px = $o.X; $py = $o.Y + 31
    $brand = Join-Path $props 'brand.txt'
    Set-Content -Path $brand -Value 'Button colour: ' -NoNewline -Encoding utf8
    $n = Np '*brand*'; if (-not $n) { $null = Open-Notepad $brand 1180 640 700 300 2; $n = Np '*brand*' }
    Front $h; Set-Clipboard -Value ' '; [R]::Move($px + 900, $py + 500, 200)
    Rec 'colour' 14 {
      Start-Sleep -Milliseconds 700
      if (-not (Close-Overlay)) { throw 'stale overlay' }
      Assert-Mine; if (-not (Open-Capture)) { throw 'overlay did not open' }; [R]::Mark('overlay'); Start-Sleep -Milliseconds 450
      Assert-Mine; [R]::Key([byte][char]'I'); [R]::Mark('key-I'); Start-Sleep -Milliseconds 300
      [R]::Move($px + 560, $py + 640, 700); Start-Sleep -Milliseconds 250
      [R]::Move($px + 482, $py + 752, 900); Start-Sleep -Milliseconds 500   # loupe onto the button's fill (right of the label)
      [R]::Click(); [R]::Mark('pick'); Start-Sleep -Milliseconds 1300
      Esc2
      $hex = (Get-Clipboard -Raw).Trim(); [R]::Mark("clip=$hex")
      Front $n.MainWindowHandle; [R]::Move(1600, 760, 400); [R]::Click(); Start-Sleep -Milliseconds 200
      Assert-Mine; [R]::Key(0x23); [R]::Combo(@(0x11), $VK.V); [R]::Mark('paste'); Start-Sleep -Milliseconds 1200   # End, paste
    }
    "clipboard: $(Get-Clipboard -Raw)"
  }
  'notes' {
    # Scrolling capture in a desktop app: the long trip notes in Notepad, L, hands off until it is stitched.
    Close-Overlay | Out-Null
    $notes = Join-Path $root 'footage\pages\trip-notes.txt'
    $h = Open-Notepad $notes 360 60 1200 930 2
    [R]::SetWindowPos($h, [IntPtr]-1, 0, 0, 0, 0, 0x0013) | Out-Null; Assert-Mine; [R]::Combo(@(0x11), 0x24)   # Ctrl+Home
    Set-Clipboard -Value ' '; [R]::Move(1200, 700, 200)
    Rec 'notes' 40 {
      Start-Sleep -Milliseconds 800
      Grab @(374, 168, 1545, 938) 'L'   # the text area only: tabs, menu and status bar stay out
      $sw = [Diagnostics.Stopwatch]::StartNew()
      while ($sw.Elapsed.TotalSeconds -lt 90) { Start-Sleep -Milliseconds 500; if ([Windows.Forms.Clipboard]::ContainsImage()) { [R]::Mark('stitched'); break } }
    }
    $img = [Windows.Forms.Clipboard]::GetImage(); if ($img) { $img.Save("$raw\notes-result.png", [Drawing.Imaging.ImageFormat]::Png); "stitched $($img.Width)x$($img.Height)" } else { 'no image on clipboard' }
  }
  'explorer' {
    # The old way to find a screenshot: two hundred look-alike files in a folder, scrolled by hand.
    $dir = Join-Path $root 'footage\Screenshots'
    Start-Process explorer.exe -ArgumentList "`"$dir`""
    $sh = New-Object -ComObject Shell.Application; $w = $null
    for ($i = 0; $i -lt 40 -and -not $w; $i++) { Start-Sleep -Milliseconds 300; $w = @($sh.Windows()) | Where-Object { $_.LocationName -eq 'Screenshots' } | Select-Object -First 1 }
    if (-not $w) { throw 'Explorer window did not open' }
    $w.Document.CurrentViewMode = 1; $w.Document.IconSize = 196
    $h = [IntPtr]$w.HWND
    [R]::SetWindowPos($h, [IntPtr]-1, 160, 70, 1600, 930, 0x0040) | Out-Null; Front $h
    [R]::Move(960, 560, 300)
    for ($i = 0; $i -lt 14; $i++) { Assert-Mine; [R]::Wheel(6); Start-Sleep -Milliseconds 350 }   # warm the thumbnails
    for ($i = 0; $i -lt 14; $i++) { Assert-Mine; [R]::Wheel(-6); Start-Sleep -Milliseconds 120 }
    Start-Sleep 1
    Rec 'explorer' 10 {
      Start-Sleep -Milliseconds 600
      for ($i = 0; $i -lt 22; $i++) { Assert-Mine; [R]::Wheel(2); Start-Sleep -Milliseconds 230 }
      [R]::Mark('scrolled'); [R]::Move(700, 480, 700); [R]::Move(1250, 640, 800); [R]::Mark('hunt')
    }
  }
  'chatscroll' {
    # Scrolling capture of a long chat (our own page): the "chats" in "web pages, chats, documents".
    Close-Overlay | Out-Null; Close-Ours
    $h = Open-App 'chat' ($base + 'longchat.html') 660 20 600 1000; Start-Sleep 2
    $o = New-Object W6+POINT; [W6]::ClientToScreen($h, [ref]$o) | Out-Null; $px = $o.X; $py = $o.Y + 31
    Front $h; Set-Clipboard -Value ' '; [R]::Move($px + 300, $py + 500, 200)
    Rec 'chatscroll' 40 {
      Start-Sleep -Milliseconds 800
      Grab @(($px + 4), ($py + 70), ($px + 580), ($py + 900)) 'L'
      $sw = [Diagnostics.Stopwatch]::StartNew()
      while ($sw.Elapsed.TotalSeconds -lt 90) { Start-Sleep -Milliseconds 500; if ([Windows.Forms.Clipboard]::ContainsImage()) { [R]::Mark('stitched'); break } }
    }
    $img = [Windows.Forms.Clipboard]::GetImage(); if ($img) { $img.Save("$raw\chat-result.png", [Drawing.Imaging.ImageFormat]::Png); "stitched $($img.Width)x$($img.Height)" } else { 'no image on clipboard' }
  }
  'close' { Close-Overlay | Out-Null; Close-Ours; Close-Term 'VIEWER' }
  default { throw "unknown take $Take" }
}
