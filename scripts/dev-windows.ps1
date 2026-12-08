# Arranca el sistema en Windows SIN Docker, en modo demostracion.
# Uso: powershell -ExecutionPolicy Bypass -File .\scripts\dev-windows.ps1
# Requiere Python 3.12 y Node.js. Usuario: admin / Admin12345x (datos de ejemplo).
$raiz = Split-Path -Parent $PSScriptRoot
$py = Join-Path $raiz "backend\.venv\Scripts\python.exe"

function Existe($c) { return [bool](Get-Command $c -ErrorAction SilentlyContinue) }

if (-not (Existe "python")) {
  Write-Host "Python no esta disponible. Instala Python 3.12 (winget install -e --id Python.Python.3.12) y abre PowerShell nuevo."
  exit 1
}
python --version *> $null
if ($LASTEXITCODE -ne 0) {
  Write-Host "El comando python es el acceso directo de la Microsoft Store. Desactivalo en Configuracion > Aplicaciones > Configuracion avanzada de aplicaciones > Alias de ejecucion."
  exit 1
}
if (-not (Existe "node")) {
  Write-Host "Node.js no esta disponible. Instala (winget install -e --id OpenJS.NodeJS.LTS) y abre PowerShell nuevo."
  exit 1
}

if (-not (Test-Path $py)) {
  Write-Host "Creando entorno virtual e instalando dependencias del backend..."
  Push-Location (Join-Path $raiz "backend")
  python -m venv .venv
  & $py -m pip install -r requirements-dev.txt
  $falla = $LASTEXITCODE
  Pop-Location
  if ($falla -ne 0) { Write-Host "Fallo la instalacion de dependencias."; exit 1 }
}
if (-not (Test-Path (Join-Path $raiz "frontend\node_modules"))) {
  Write-Host "Instalando dependencias del frontend..."
  Push-Location (Join-Path $raiz "frontend")
  npm.cmd install
  $falla = $LASTEXITCODE
  Pop-Location
  if ($falla -ne 0) { Write-Host "Fallo npm install."; exit 1 }
}

$b = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b)
$key = -join ($b | ForEach-Object { $_.ToString("x2") })
$bd = Join-Path $env:TEMP "contrataciones-dev.db"

$api = "`$env:SECRET_KEY='$key'; `$env:ADMIN_PASSWORD='Admin12345x'; `$env:DEMO_DATA='1'; `$env:DB_PATH='$bd'; Set-Location '$raiz\backend'; & '.\.venv\Scripts\python.exe' -m uvicorn app.main:app --reload"
$web = "Set-Location '$raiz\frontend'; npm.cmd run dev"

Start-Process powershell -ArgumentList @("-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $api)
Start-Process powershell -ArgumentList @("-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $web)

Write-Host "Esperando a que arranque..."
Start-Sleep -Seconds 8
Start-Process "http://localhost:5173"
Write-Host "Listo: http://localhost:5173  (usuario admin / Admin12345x). Para apagar, cierra las dos ventanas nuevas."
