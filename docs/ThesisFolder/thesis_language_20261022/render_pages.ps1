$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
[void][Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf,ContentType=WindowsRuntime]
[void][Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
$opMethod=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'} | Select-Object -First 1
$actMethod=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and -not $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction'} | Select-Object -First 1
function AwaitOp($operation,$type){$task=$opMethod.MakeGenericMethod($type).Invoke($null,@($operation));$task.Wait();return $task.Result}
function AwaitAction($action){$task=$actMethod.Invoke($null,@($action));$task.Wait()}
$work='C:\Repos\MscThesis\generated_files\thesis_language_20261022'
$file=AwaitOp ([Windows.Storage.StorageFile]::GetFileFromPathAsync((Join-Path $work 'Diplomamunka_piszkozat.pdf'))) ([Windows.Storage.StorageFile])
$pdf=AwaitOp ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
$out=Join-Path $work 'pages';[void][IO.Directory]::CreateDirectory($out)
for($i=0;$i -lt $pdf.PageCount;$i++) {
 $page=$pdf.GetPage($i);$stream=[Windows.Storage.Streams.InMemoryRandomAccessStream]::new()
 $opt=[Windows.Data.Pdf.PdfPageRenderOptions]::new();$opt.DestinationWidth=1200
 AwaitAction ($page.RenderToStreamAsync($stream,$opt))
 $read=[System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($stream)
 $dest=[IO.File]::Create((Join-Path $out ('page-{0:D3}.png' -f ($i+1))))
 $read.CopyTo($dest);$dest.Dispose();$read.Dispose();$stream.Dispose();$page.Dispose()
}
Write-Output ('Rendered '+$pdf.PageCount+' pages to '+$out)
