# Usage: .\voice_lines.ps1 -Name colors
# Reads lines/<Name>.txt (one line per clip) and writes build/<Name>_00.wav, _01.wav, ...
param([Parameter(Mandatory)][string]$Name)
Add-Type -AssemblyName System.Speech
$lines = Get-Content (Join-Path $PSScriptRoot "lines\$Name.txt") -Encoding UTF8 | Where-Object { $_.Trim() }
$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(44100, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
for ($i = 0; $i -lt $lines.Count; $i++) {
  $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
  $s.SelectVoice('Microsoft Zira Desktop')
  $s.SetOutputToWaveFile((Join-Path $PSScriptRoot ("build\{0}_{1:D2}.wav" -f $Name, $i)), $fmt)
  $text = [System.Security.SecurityElement]::Escape($lines[$i])
  $s.SpeakSsml('<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US"><prosody pitch="+25%" rate="-12%">' + $text + '</prosody></speak>')
  $s.Dispose()
}
"done $($lines.Count) lines for $Name"
