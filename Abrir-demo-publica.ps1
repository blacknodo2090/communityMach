# Abre la interfaz original de Django en una dirección HTTPS de ngrok.
$ErrorActionPreference = 'Stop'
$release = Join-Path $PSScriptRoot '.instancia'
$python = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
$ngrok = (Get-Command ngrok.exe -ErrorAction SilentlyContinue).Source
if (!$ngrok) {
    $ngrok = (Get-Item "$env:LOCALAPPDATA/Microsoft/WinGet/Packages/Ngrok.Ngrok*/ngrok.exe" | Select-Object -First 1).FullName
}
$probe = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, 0)
$probe.Start()
$port = $probe.LocalEndpoint.Port
$probe.Stop()
$log = Join-Path $release ("ngrok-" + [guid]::NewGuid().ToString("N") + ".log")
$uri = $null
$pedirClave = !$env:NGROK_AUTHTOKEN -and !(Test-Path "$env:LOCALAPPDATA/ngrok/ngrok.yml")
try {
    if ($pedirClave) {
        $clave = Read-Host 'Authtoken de tu cuenta ngrok (entrada oculta)' -AsSecureString
        $env:NGROK_AUTHTOKEN = [System.Net.NetworkCredential]::new('', $clave).Password
    }
    $tunel = Start-Process $ngrok -ArgumentList 'http',"http://127.0.0.1:$port",'--inspect=false','--log=stdout','--log-format=json' -WindowStyle Hidden -RedirectStandardOutput $log -PassThru
    if ($pedirClave) { Remove-Item Env:NGROK_AUTHTOKEN }
    for ($i=0; $i -lt 45; $i++) {
        Start-Sleep -Seconds 1
        foreach ($line in (Get-Content -LiteralPath $log)) {
            try { $event = ConvertFrom-Json $line } catch { continue }
            if ($event.url -like 'https://*' -and $event.msg -eq 'started tunnel') { $uri=[uri]$event.url; break }
        }
        if ($uri -or $tunel.HasExited) { break }
    }
    if (!$uri) { throw "ngrok no entregó un enlace HTTPS. Revisa $log y la versión de ngrok." }
    $server = Start-Process $python -ArgumentList 'servir_demo.py',$port,$uri.Host -WorkingDirectory "$release/app" -WindowStyle Hidden -PassThru
    $ready = $false
    for ($i=0; $i -lt 15; $i++) {
        try {
            $r=Invoke-WebRequest $uri -Headers @{'ngrok-skip-browser-warning'='1'} -UseBasicParsing -TimeoutSec 5
            if ($r.Content.Contains('market.css') -or $r.Content.Contains('market.')) { $ready=$true; break }
        } catch { Start-Sleep -Seconds 1 }
    }
    if (!$ready) { throw 'El enlace todavía no sirve la web de Django.' }
    Write-Host "Abre en tu celular: ${uri}#match"
    Write-Host 'Mantén esta ventana abierta. Ctrl+C cierra el túnel.'
    while (!$tunel.HasExited -and !$server.HasExited) { Start-Sleep -Seconds 2 }
} finally {
    if ($pedirClave -and $env:NGROK_AUTHTOKEN) { Remove-Item Env:NGROK_AUTHTOKEN }
    foreach ($p in @($server,$tunel)) { if ($p -and !$p.HasExited) { $p.Kill() } }
}
