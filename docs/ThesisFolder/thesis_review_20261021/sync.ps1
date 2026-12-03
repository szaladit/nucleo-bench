$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$root = 'C:\Repos\MscThesis'
$work = Join-Path $root 'generated_files\thesis_review_20261021'
$target = Join-Path $root 'docs\Diplomamunka_piszkozat.docx'
$backup = Join-Path $work 'Diplomamunka_piszkozat.before.docx'
if (-not (Test-Path -LiteralPath $backup)) { Copy-Item -LiteralPath $target -Destination $backup }
$beforeHash = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
$z = [IO.Compression.ZipFile]::OpenRead($target)
$r = [IO.StreamReader]::new($z.GetEntry('word/document.xml').Open())
$x = [Xml.XmlDocument]::new()
$x.PreserveWhitespace = $true
$x.LoadXml($r.ReadToEnd())
$r.Dispose(); $z.Dispose()
$uri = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
$ns = [Xml.XmlNamespaceManager]::new($x.NameTable); $ns.AddNamespace('w',$uri)
$body = $x.SelectSingleNode('//w:body',$ns)
$paras = @($body.SelectNodes('w:p',$ns))
$images = @($paras | Where-Object { $_.SelectSingleNode('.//w:drawing',$ns) -and ($paras.IndexOf($_) -ge 243) -and ($paras.IndexOf($_) -lt 561) } | ForEach-Object {$_.CloneNode($true)})
if ($images.Count -ne 4) { throw 'Expected four preserved literature images.' }
$script:imageIndex = 0
$data = Get-Content -LiteralPath (Join-Path $work 'content.json') -Raw -Encoding UTF8 | ConvertFrom-Json

function E([string]$tag) { return $x.CreateElement('w',$tag,$uri) }
function A($node,[string]$key,[string]$value) { [void]$node.SetAttribute($key,$uri,$value) }
function P([string]$text,[string]$style='NormlWeb') {
    $p=E 'p'; $pr=E 'pPr'; $st=E 'pStyle'; A $st 'val' $style; [void]$pr.AppendChild($st)
    $widow=E 'widowControl'; [void]$pr.AppendChild($widow); [void]$p.AppendChild($pr)
    $run=E 'r'; $parts=$text -split "`n"
    for($j=0;$j -lt $parts.Count;$j++) {
        if($j -gt 0) { [void]$run.AppendChild((E 'br')) }
        $t=E 't'; [void]$t.SetAttribute('space','http://www.w3.org/XML/1998/namespace','preserve'); $t.InnerText=$parts[$j]; [void]$run.AppendChild($t)
    }
    [void]$p.AppendChild($run); return ,$p
}
function Block($block) {
    switch($block.kind) {
        'h' {
            $p=P $block.text ('Cmsor'+$block.level)
            $pr=$p.SelectSingleNode('w:pPr',$ns)
            [void]$pr.AppendChild((E 'keepNext')); [void]$pr.AppendChild((E 'keepLines'))
            if($block.level -eq 1) {[void]$pr.AppendChild((E 'pageBreakBefore'))}
            return ,$p
        }
        'image' {
            if($script:imageIndex -ge $images.Count) {throw 'Image mismatch'}
            $img=$images[$script:imageIndex]; $script:imageIndex++; return ,$img
        }
        'code' {return ,(P $block.text)}
        'bullet' {return ,(P ([char]0x2022+' '+$block.text))}
        'table' {
            $tbl=E 'tbl'; $pr=E 'tblPr';$width=E 'tblW';A $width 'w' '5000';A $width 'type' 'pct';[void]$pr.AppendChild($width)
            $borders=E 'tblBorders';foreach($side in @('top','left','bottom','right','insideH','insideV')){$bd=E $side;A $bd 'val' 'single';A $bd 'sz' '4';A $bd 'color' 'D9D9D9';[void]$borders.AppendChild($bd)};[void]$pr.AppendChild($borders)
            $m=E 'tblCellMar';foreach($side in @('top','left','bottom','right')){$v=E $side;A $v 'w' '90';A $v 'type' 'dxa';[void]$m.AppendChild($v)};[void]$pr.AppendChild($m);[void]$tbl.AppendChild($pr)
            $grid=E 'tblGrid';$columns=$block.rows[0].Count
            $colWidths=if($columns -eq 3){@(1900,3400,3700)}else{@(1..$columns|ForEach-Object{[int](9000/$columns)})}
            foreach($cw in $colWidths){$gc=E 'gridCol';A $gc 'w' ([string]$cw);[void]$grid.AppendChild($gc)};[void]$tbl.AppendChild($grid)
            for($ri=0;$ri -lt $block.rows.Count;$ri++){
                $tr=E 'tr';$trp=E 'trPr';[void]$trp.AppendChild((E 'cantSplit'));if($ri -eq 0){[void]$trp.AppendChild((E 'tblHeader'))};[void]$tr.AppendChild($trp)
                for($ci=0;$ci -lt $columns;$ci++){
                    $tc=E 'tc';$tcp=E 'tcPr';$w=E 'tcW';A $w 'w' ([string]$colWidths[$ci]);A $w 'type' 'dxa';[void]$tcp.AppendChild($w)
                    $va=E 'vAlign';A $va 'val' 'center';[void]$tcp.AppendChild($va)
                    if($ri -eq 0){$sh=E 'shd';A $sh 'fill' 'E7E6E6';[void]$tcp.AppendChild($sh)}
                    [void]$tc.AppendChild($tcp);$cp=P ([string]$block.rows[$ri][$ci]);$ppr=$cp.SelectSingleNode('w:pPr',$ns)
                    $sp=E 'spacing';A $sp 'before' '40';A $sp 'after' '40';A $sp 'line' '240';A $sp 'lineRule' 'auto';[void]$ppr.AppendChild($sp)
                    $rp=E 'rPr';$sz=E 'sz';A $sz 'val' '20';[void]$rp.AppendChild($sz);if($ri -eq 0){[void]$rp.AppendChild((E 'b'))};[void]$cp.SelectSingleNode('w:r',$ns).PrependChild($rp)
                    [void]$tc.AppendChild($cp);[void]$tr.AppendChild($tc)
                };[void]$tbl.AppendChild($tr)
            };return ,$tbl
        }
        default {return ,(P $block.text)}
    }
}
# Replace abstract prose; retain the existing headings and front-matter boundaries.
for($i=180;$i -le 182;$i++){[void]$body.RemoveChild($paras[$i])}
foreach($b in $data.hu){[void]$body.InsertBefore((Block $b),$paras[183])}
for($i=185;$i -le 189;$i++){[void]$body.RemoveChild($paras[$i])}
foreach($b in $data.en){[void]$body.InsertBefore((Block $b),$paras[190])}
$start=$paras[192]
$sect=$body.SelectSingleNode('w:sectPr',$ns)
$cursor=$start
while($cursor -and $cursor -ne $sect){$next=$cursor.NextSibling;[void]$body.RemoveChild($cursor);$cursor=$next}
foreach($chapter in $data.chapters){foreach($b in $chapter.blocks){$new=Block $b; if($sect){[void]$body.InsertBefore($new,$sect)}else{[void]$body.AppendChild($new)}}}
if($script:imageIndex -ne 4){throw 'Not all images inserted.'}
$candidate=Join-Path $work 'Diplomamunka_piszkozat.candidate.docx'
Copy-Item -LiteralPath $target -Destination $candidate -Force
$z=[IO.Compression.ZipFile]::Open($candidate,[IO.Compression.ZipArchiveMode]::Update)
$entry=$z.GetEntry('word/document.xml');$entry.Delete();$entry=$z.CreateEntry('word/document.xml')
$writer=[Xml.XmlWriter]::Create($entry.Open(),[Xml.XmlWriterSettings]@{Encoding=[Text.UTF8Encoding]::new($false);Indent=$false})
$x.Save($writer);$writer.Dispose();$z.Dispose()
if((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $beforeHash){throw 'Source changed during update; candidate retained.'}
Copy-Item -LiteralPath $candidate -Destination $target -Force
Write-Output "Updated: $target"
Write-Output "Backup: $backup"
Write-Output "Body paragraphs: $($body.SelectNodes('w:p',$ns).Count)"
