$ErrorActionPreference = 'Stop'

$webRoot = Join-Path $PSScriptRoot '..\web\dashboard'
$html = Get-Content -Raw (Join-Path $webRoot 'index.html')
$leafletCss = Get-Content -Raw (Join-Path $webRoot 'vendor\leaflet.css')
$appCss = Get-Content -Raw (Join-Path $webRoot 'styles.css')
$leafletJs = Get-Content -Raw (Join-Path $webRoot 'vendor\leaflet.js')
$districtJs = Get-Content -Raw (Join-Path $webRoot 'data\almaty-districts.js')
$backtestJson = Get-Content -Raw (Join-Path $PSScriptRoot '..\model\backtest_results.json')
$appJs = Get-Content -Raw (Join-Path $webRoot 'app.js')

$html = $html.Replace('<link rel="stylesheet" href="vendor/leaflet.css">', "<style>`n$leafletCss`n</style>")
$html = $html.Replace('<link rel="stylesheet" href="styles.css">', "<style>`n$appCss`n</style>")
$html = $html.Replace('<script src="vendor/leaflet.js"></script>', "<script>`n$leafletJs`n</script>")
$html = $html.Replace('<script src="data/almaty-districts.js"></script>', "<script>`n$districtJs`n</script>")
$html = $html.Replace('<script>window.BACKTEST_RESULTS = null;</script>', "<script>window.BACKTEST_RESULTS = $backtestJson;</script>")
$html = $html.Replace('<script src="app.js"></script>', "<script>`n$appJs`n</script>")

foreach ($asset in @('validation-data.js', 'validation.js')) {
    $content = Get-Content -Raw -Encoding utf8 (Join-Path $webRoot $asset)
    $html = $html.Replace('<script src="' + $asset + '"></script>', "<script>`n$content`n</script>")
}

$output = Join-Path $webRoot 'preview.html'
$html | Set-Content -LiteralPath $output -Encoding utf8NoBOM
Write-Output "Built standalone preview: $output"
