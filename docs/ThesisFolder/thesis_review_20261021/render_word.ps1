$ErrorActionPreference='Stop'
$work='C:\Repos\MscThesis\generated_files\thesis_review_20261021'
$path='C:\Repos\MscThesis\docs\Diplomamunka_piszkozat.docx'
$word=$null;$doc=$null
try {
 $word=New-Object -ComObject Word.Application
 $word.Visible=$false;$word.DisplayAlerts=0
 $doc=$word.Documents.Open($path,$false,$false,$false)
 $doc.Repaginate()
 foreach($toc in $doc.TablesOfContents){$toc.Update()}
 $doc.Fields.Update() | Out-Null
 $doc.Repaginate()
 $doc.Save()
 $pdf=Join-Path $work 'Diplomamunka_piszkozat.pdf'
 $doc.ExportAsFixedFormat($pdf,17)
 $headings=@()
 foreach($p in $doc.Paragraphs){if($p.OutlineLevel -lt 4){$headings+=@{text=$p.Range.Text.Trim();level=[int]$p.OutlineLevel;page=[int]$p.Range.Information(3)}}}
 $headings | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $work 'headings_pages.json') -Encoding UTF8
 Write-Output ('Pages: '+$doc.ComputeStatistics(2))
 Write-Output ('PDF: '+$pdf)
} finally {
 if($doc){$doc.Close(0);[void][Runtime.InteropServices.Marshal]::ReleaseComObject($doc)}
 if($word){$word.Quit();[void][Runtime.InteropServices.Marshal]::ReleaseComObject($word)}
}
