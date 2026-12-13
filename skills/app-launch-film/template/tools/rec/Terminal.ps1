# Opens a clean Windows Terminal window (no user name in the prompt) and places it.
# Usage: . tools/rec/Input.ps1; . tools/rec/Terminal.ps1; $h = Open-Term -Title TUT -X 0 -Y 0 -W 1280 -H 720 -Dir <dir>
function Open-Term([string]$Title, [int]$X, [int]$Y, [int]$W, [int]$H, [string]$Dir, [string]$Prompt = 'dev@laptop:~/web$ ') {
  $esc = [char]27
  $ps = "function prompt { `"$esc[1;32mdev@laptop$esc[0m:$esc[1;34m~/web$esc[0m`$ `" }; Set-Location '$Dir'; Clear-Host"
  $enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($ps))
  Start-Process wt -ArgumentList "-w new --title $Title --suppressApplicationTitle powershell -NoLogo -NoExit -EncodedCommand $enc"
  for ($i = 0; $i -lt 60; $i++) {
    Start-Sleep -Milliseconds 250
    $p = Get-Process WindowsTerminal -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -eq $Title } | Select-Object -First 1
    if ($p) { break }
  }
  if (-not $p) { throw "terminal $Title did not appear" }
  $h = $p.MainWindowHandle
  [R]::SetWindowPos($h, [IntPtr]-1, $X, $Y, $W, $H, 0x0040) | Out-Null   # topmost, show
  [R]::SetForegroundWindow($h) | Out-Null
  return $h
}
function Close-Term([string]$Title) {
  Get-Process WindowsTerminal -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -eq $Title } | ForEach-Object { $_.CloseMainWindow() | Out-Null }
}
