# Creates or updates the video work folder. Never overwrites existing files.
param([string]$Path = (Join-Path $HOME 'KidsVideos'))
$ErrorActionPreference = 'Stop'
$src = (Resolve-Path (Join-Path $PSScriptRoot '..\assets\toolkit')).Path
foreach ($d in '', 'lines', 'build', 'output') { New-Item -ItemType Directory -Force (Join-Path $Path $d) | Out-Null }
$added = 0
Get-ChildItem $src -Recurse -File | ForEach-Object {
  $dst = Join-Path $Path $_.FullName.Substring($src.Length + 1)
  if (-not (Test-Path $dst)) { Copy-Item $_.FullName $dst; $added++ }
}
"Work folder: $Path ($added files added)"

$problems = @()
if (Get-Command python -ErrorAction SilentlyContinue) {
  foreach ($m in 'numpy', 'PIL', 'imageio_ffmpeg') {
    python -c "import importlib.util,sys; sys.exit(importlib.util.find_spec('$m') is None)"
    if ($LASTEXITCODE) { $problems += "Python package missing: $m (PIL comes from 'pillow')" }
  }
} else { $problems += 'Python is not installed' }
Add-Type -AssemblyName System.Speech
$voices = (New-Object System.Speech.Synthesis.SpeechSynthesizer).GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Name }
if ($voices -notcontains 'Microsoft Zira Desktop') { $problems += 'Voice missing: Microsoft Zira Desktop' }
if (-not (Test-Path 'C:\Windows\Fonts\comicbd.ttf')) { $problems += 'Font missing: Comic Sans MS Bold' }
if ($problems) { $problems | ForEach-Object { "PROBLEM: $_" }; exit 1 }
'All tools ready'
