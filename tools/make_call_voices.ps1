# Speaks every line of calls.json with the voice built into Windows. make_calls.py does the rest.
Add-Type -AssemblyName System.Speech
$out = Join-Path $PSScriptRoot "voice"
$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(44100, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
$calls = Get-Content (Join-Path $PSScriptRoot "calls.json") -Raw -Encoding utf8 | ConvertFrom-Json
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice("Microsoft Zira Desktop"); $s.Rate = -1
foreach ($night in $calls.PSObject.Properties) {
    $k = 0
    foreach ($line in $night.Value) {
        $s.SetOutputToWaveFile((Join-Path $out "call_$($night.Name)_$k.wav"), $fmt)
        $s.Speak([string]$line[0]); $k++
    }
}
$s.Dispose()
