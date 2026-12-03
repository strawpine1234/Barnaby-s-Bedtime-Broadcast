# Raw speech from the voices built into Windows. make_audio.py turns it into characters.
Add-Type -AssemblyName System.Speech
$out = Join-Path $PSScriptRoot "voice"
$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(44100, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
function Say-Line($file, $voice, $rate, $text) {
    $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
    $s.SelectVoice($voice); $s.Rate = $rate
    $s.SetOutputToWaveFile((Join-Path $out "$file.wav"), $fmt)
    $s.Speak($text); $s.Dispose()
}
$z = "Microsoft Zira Desktop"
$i = 1
foreach ($n in "One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten") { Say-Line "count_$i" $z -1 $n; $i++ }
Say-Line "ready" $z -3 "Ready, or not!"
Say-Line "found" $z -2 "You found me!"
Say-Line "win" $z -2 "You win!"
Say-Line "goodnight" "Microsoft David Desktop" -4 "Goodnight."
