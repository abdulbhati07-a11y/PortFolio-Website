$ErrorActionPreference = 'Stop'
$resumeRoot = Join-Path $PSScriptRoot '../public/assets/resumes'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    foreach ($track in @('data-science', 'web-developer')) {
        $docx = (Resolve-Path -LiteralPath (Join-Path $resumeRoot "abdullah-$track-resume.docx")).Path
        $pdf = [System.IO.Path]::ChangeExtension($docx, '.pdf')
        $document = $word.Documents.Open($docx, $false, $true)
        try {
            $document.ExportAsFixedFormat($pdf, 17)
            Write-Output $pdf
        } finally {
            $document.Close(0)
        }
    }
} finally {
    $word.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word)
}
