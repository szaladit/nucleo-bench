$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.IO.Compression
$path=(Resolve-Path docs/Diplomamunka_piszkozat.docx).Path
$z=[IO.Compression.ZipFile]::Open($path,[IO.Compression.ZipArchiveMode]::Update)
$r=[IO.StreamReader]::new($z.GetEntry('word/document.xml').Open());$x=[Xml.XmlDocument]::new();$x.PreserveWhitespace=$true;$x.LoadXml($r.ReadToEnd());$r.Dispose()
$ns=[Xml.XmlNamespaceManager]::new($x.NameTable);$uri='http://schemas.openxmlformats.org/wordprocessingml/2006/main';$ns.AddNamespace('w',$uri)
$count=0
foreach($p in $x.SelectNodes('//w:body//w:p',$ns)) {
 $text=($p.SelectNodes('.//w:t',$ns)|ForEach-Object{$_.InnerText}) -join ''
 if($text -in @('Absztrakt','Abstract','Tartalomjegyzék','Köszönetnyilvánítás')) {
  foreach($run in $p.SelectNodes('w:r',$ns)){
   $pr=$run.SelectSingleNode('w:rPr',$ns);if(-not $pr){$pr=$x.CreateElement('w','rPr',$uri);[void]$run.PrependChild($pr)}
   $c=$pr.SelectSingleNode('w:color',$ns);if($c){[void]$pr.RemoveChild($c)}
   $c=$x.CreateElement('w','color',$uri);[void]$c.SetAttribute('val',$uri,'000000');[void]$pr.AppendChild($c)
  }
  if($text -in @('Abstract','Tartalomjegyzék')){
   $pr=$p.SelectSingleNode('w:pPr',$ns);if(-not $pr){$pr=$x.CreateElement('w','pPr',$uri);[void]$p.PrependChild($pr)}
   if(-not $pr.SelectSingleNode('w:pageBreakBefore',$ns)){[void]$pr.AppendChild($x.CreateElement('w','pageBreakBefore',$uri))};$count++
  }
 }
}
$z.GetEntry('word/document.xml').Delete();$entry=$z.CreateEntry('word/document.xml')
$writer=[Xml.XmlWriter]::Create($entry.Open(),[Xml.XmlWriterSettings]@{Encoding=[Text.UTF8Encoding]::new($false);Indent=$false});$x.Save($writer);$writer.Dispose();$z.Dispose()
Write-Output ('Front-matter page breaks: '+$count)
