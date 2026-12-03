# Gera WAV 16 kHz mono com a voz Microsoft Maria (pt-BR) para cada relato SINTÉTICO do roteiro.
param([string]$Roteiro, [string]$Saida)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Maria Desktop')
$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
$itens = Get-Content -Raw -Encoding UTF8 $Roteiro | ConvertFrom-Json
foreach ($i in $itens) {
  $s.SetOutputToWaveFile((Join-Path $Saida ($i.id + '.wav')), $fmt)
  $s.Speak($i.texto)
}
$s.SetOutputToNull()
"ok $($itens.Count)"
