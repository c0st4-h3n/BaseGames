# Servidor local do Forcado para Windows, sem instalar nada. O jogo abre no navegador; feche esta janela para parar.
$ErrorActionPreference = 'Stop'
$raiz = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot 'web'))
$tipos = @{ '.html' = 'text/html; charset=utf-8'; '.js' = 'text/javascript; charset=utf-8'; '.json' = 'application/json'; '.jpg' = 'image/jpeg'; '.png' = 'image/png'; '.css' = 'text/css'; '.woff2' = 'font/woff2' }
$ouvinte = $null
foreach ($porta in 8123..8133) {
  $l = New-Object System.Net.HttpListener
  $l.Prefixes.Add("http://localhost:$porta/")
  try { $l.Start(); $ouvinte = $l; break } catch { }
}
if (-not $ouvinte) { Write-Host 'Nenhuma porta livre entre 8123 e 8133.'; exit 1 }
$url = "http://localhost:$porta/"
Write-Host "Forcado em $url  (feche esta janela para parar)"
if (-not $env:SEM_NAVEGADOR) { Start-Process $url }
while ($ouvinte.IsListening) {
  $c = $ouvinte.GetContext(); $r = $c.Response
  try {
    $nome = [Uri]::UnescapeDataString($c.Request.Url.AbsolutePath).TrimStart('/'); if (-not $nome) { $nome = 'index.html' }
    $arq = [IO.Path]::GetFullPath((Join-Path $raiz $nome))
    if ($arq.StartsWith($raiz) -and [IO.File]::Exists($arq)) {
      $b = [IO.File]::ReadAllBytes($arq); $t = $tipos[[IO.Path]::GetExtension($arq).ToLower()]; if (-not $t) { $t = 'application/octet-stream' }
      $r.ContentType = $t; $r.Headers.Add('Cache-Control', 'no-cache'); $r.ContentLength64 = $b.Length; $r.OutputStream.Write($b, 0, $b.Length)
    } else { $r.StatusCode = 404 }
  } catch { } finally { try { $r.Close() } catch { } }
}
