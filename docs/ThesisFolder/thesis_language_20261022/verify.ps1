$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$work=Join-Path (Get-Location) 'generated_files/thesis_language_20261022'
$z=[IO.Compression.ZipFile]::OpenRead((Resolve-Path docs/Diplomamunka_piszkozat.docx))
$r=[IO.StreamReader]::new($z.GetEntry('word/document.xml').Open());[xml]$x=$r.ReadToEnd();$r.Dispose()
$ns=[Xml.XmlNamespaceManager]::new($x.NameTable);$ns.AddNamespace('w','http://schemas.openxmlformats.org/wordprocessingml/2006/main')
$text=($x.SelectNodes('//w:p',$ns)|ForEach-Object{($_.SelectNodes('.//w:t',$ns)|ForEach-Object{$_.InnerText}) -join ''}) -join "`n"
$data=Get-Content (Join-Path $work 'content.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$missing=@()
foreach($block in (@($data.hu)+@($data.en)+@($data.chapters | ForEach-Object {$_.blocks}))){
 if($block.kind -eq 'image'){continue}
 if($block.kind -eq 'table'){$values=@($block.rows|ForEach-Object{$_|ForEach-Object{[string]$_}})}else{$values=@($block.text)}
 foreach($v in $values){foreach($line in ($v -split "`n")){if($line -and -not $text.Contains($line)){$missing+=$line}}}
}
if($missing.Count){$missing|ConvertTo-Json|Set-Content (Join-Path $work 'missing.json') -Encoding UTF8;throw ($missing.Count.ToString()+' missing content fragments')}
$before=[IO.Compression.ZipFile]::OpenRead((Join-Path $work 'Diplomamunka_piszkozat.before.docx'))
$sameMedia=0
foreach($e in $before.Entries|Where-Object{$_.FullName -like 'word/media/*'}){
 $other=$z.GetEntry($e.FullName);if(-not $other){throw ('Missing media '+$e.FullName)}
 $sha=[Security.Cryptography.SHA256]::Create();$a=$e.Open();$b=$other.Open();$ha=[Convert]::ToBase64String($sha.ComputeHash($a));$hb=[Convert]::ToBase64String($sha.ComputeHash($b));$a.Dispose();$b.Dispose();$sha.Dispose();if($ha -ne $hb){throw ('Changed media '+$e.FullName)};$sameMedia++
}
$z.Dispose();$before.Dispose()
Write-Output ('All chapter text fragments present; preserved media parts: '+$sameMedia)
