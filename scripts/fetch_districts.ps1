$ErrorActionPreference = 'Stop'

$districts = @(
  @{ id = 'alatau'; query = 'Алатау ауданы, Алматы, Қазақстан'; en = 'Alatau'; ru = 'Алатауский'; kk = 'Алатау' },
  @{ id = 'almaly'; query = 'Алмалы ауданы, Алматы, Қазақстан'; en = 'Almaly'; ru = 'Алмалинский'; kk = 'Алмалы' },
  @{ id = 'auezov'; query = 'Әуезов ауданы, Алматы, Қазақстан'; en = 'Auezov'; ru = 'Ауэзовский'; kk = 'Әуезов' },
  @{ id = 'bostandyk'; query = 'Бостандық ауданы, Алматы, Қазақстан'; en = 'Bostandyk'; ru = 'Бостандыкский'; kk = 'Бостандық' },
  @{ id = 'zhetysu'; query = 'Жетісу ауданы, Алматы, Қазақстан'; en = 'Zhetysu'; ru = 'Жетысуский'; kk = 'Жетісу' },
  @{ id = 'medeu'; query = 'Медеу ауданы, Алматы, Қазақстан'; en = 'Medeu'; ru = 'Медеуский'; kk = 'Медеу' },
  @{ id = 'nauryzbay'; query = 'Наурызбай ауданы, Алматы, Қазақстан'; en = 'Nauryzbay'; ru = 'Наурызбайский'; kk = 'Наурызбай' },
  @{ id = 'turksib'; query = 'Түрксіб ауданы, Алматы, Қазақстан'; en = 'Turksib'; ru = 'Турксибский'; kk = 'Түрксіб' }
)

$headers = @{ 'User-Agent' = 'CO-Vision/1.0 (github.com/dok1o/CO-Vision)' }
$features = foreach ($district in $districts) {
  $encoded = [uri]::EscapeDataString($district.query)
  $url = "https://nominatim.openstreetmap.org/search?format=geojson&polygon_geojson=1&limit=1&q=$encoded"
  $result = Invoke-RestMethod -Uri $url -Headers $headers -TimeoutSec 45
  if (-not $result.features -or $result.features.Count -eq 0) {
    throw "No boundary returned for $($district.id)"
  }

  [pscustomobject]@{
    type = 'Feature'
    properties = [ordered]@{
      id = $district.id
      name_en = $district.en
      name_ru = $district.ru
      name_kk = $district.kk
      source = 'OpenStreetMap contributors'
      osm_id = $result.features[0].properties.osm_id
    }
    geometry = $result.features[0].geometry
  }

  Start-Sleep -Seconds 1
}

$collection = [ordered]@{
  type = 'FeatureCollection'
  features = @($features)
}

$outputDirectory = Join-Path $PSScriptRoot '..\web\dashboard\data'
New-Item -ItemType Directory -Force -Path $outputDirectory | Out-Null
$outputPath = Join-Path $outputDirectory 'almaty-districts.geojson'
$json = $collection | ConvertTo-Json -Depth 100 -Compress
$json | Set-Content -LiteralPath $outputPath -Encoding utf8NoBOM
$scriptPath = Join-Path $outputDirectory 'almaty-districts.js'
"window.ALMATY_DISTRICTS = $json;" | Set-Content -LiteralPath $scriptPath -Encoding utf8NoBOM

Write-Output "Saved $($features.Count) district boundaries to $outputPath and $scriptPath"
$features | ForEach-Object {
  Write-Output ("{0}: OSM relation {1}, {2}" -f $_.properties.id, $_.properties.osm_id, $_.geometry.type)
}
