$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.IO.Compression
$root='C:\Repos\MscThesis'
$work=Join-Path $root 'generated_files\thesis_language_20261022'
$target=Join-Path $root 'docs\Diplomamunka_piszkozat.docx'
$backup=Join-Path $work 'Diplomamunka_piszkozat.before.docx'
if(-not(Test-Path -LiteralPath $backup)){Copy-Item -LiteralPath $target -Destination $backup}
$sourceHash=(Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
$changes=Get-Content -LiteralPath (Join-Path $work 'incremental_mappings.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$map=@{};$hits=@{}
foreach($c in $changes){
 $key=$c.before.Replace("`n",'')
 if($map.ContainsKey($key) -and $map[$key] -ne $c.after){throw 'Conflicting replacements'}
 $map[$key]=$c.after;$hits[$key]=0
}
$z=[IO.Compression.ZipFile]::OpenRead($target)
$r=[IO.StreamReader]::new($z.GetEntry('word/document.xml').Open())
$x=[Xml.XmlDocument]::new();$x.PreserveWhitespace=$true;$x.LoadXml($r.ReadToEnd());$r.Dispose();$z.Dispose()
$uri='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
$ns=[Xml.XmlNamespaceManager]::new($x.NameTable);$ns.AddNamespace('w',$uri)
$updates=0
foreach($p in $x.SelectNodes('//w:body//w:p',$ns)){
 $key=($p.SelectNodes('.//w:t',$ns)|ForEach-Object{$_.InnerText}) -join ''
 if(-not $map.ContainsKey($key)){continue}
 if($p.SelectSingleNode('.//w:drawing',$ns)){throw 'Unexpected drawing in text paragraph'}
 $firstPr=$p.SelectSingleNode('w:r/w:rPr',$ns)
 if($firstPr){$firstPr=$firstPr.CloneNode($true)}
 foreach($node in @($p.ChildNodes)){if($node.LocalName -in @('r','hyperlink')){[void]$p.RemoveChild($node)}}
 $run=$x.CreateElement('w','r',$uri)
 if($firstPr){[void]$run.AppendChild($firstPr)}
 $parts=$map[$key] -split "`n"
 for($i=0;$i -lt $parts.Count;$i++){
  if($i -gt 0){[void]$run.AppendChild($x.CreateElement('w','br',$uri))}
  $t=$x.CreateElement('w','t',$uri);[void]$t.SetAttribute('space','http://www.w3.org/XML/1998/namespace','preserve');$t.InnerText=$parts[$i];[void]$run.AppendChild($t)
 }
 [void]$p.AppendChild($run);$hits[$key]++;$updates++
}
$missing=@($hits.Keys|Where-Object{$hits[$_] -eq 0})
if($missing.Count){$missing|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $work 'unmatched.json') -Encoding UTF8;throw ($missing.Count.ToString()+' source paragraphs no longer match; original retained')}
$candidate=Join-Path $work 'Diplomamunka_piszkozat.candidate.docx'
Copy-Item -LiteralPath $target -Destination $candidate -Force
$z=[IO.Compression.ZipFile]::Open($candidate,[IO.Compression.ZipArchiveMode]::Update)
$z.GetEntry('word/document.xml').Delete();$e=$z.CreateEntry('word/document.xml')
$writer=[Xml.XmlWriter]::Create($e.Open(),[Xml.XmlWriterSettings]@{Encoding=[Text.UTF8Encoding]::new($false);Indent=$false})
$x.Save($writer);$writer.Dispose();$z.Dispose()
if((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $sourceHash){throw 'Source changed during editing; candidate retained'}
Copy-Item -LiteralPath $candidate -Destination $target -Force
Write-Output ('Updated paragraphs/cells: '+$updates)
Write-Output ('Backup: '+$backup)
