# Uso: .\iniciar.ps1 [iniciar|detener|logs]
# Si PowerShell bloquea el script: powershell -ExecutionPolicy Bypass -File .\iniciar.ps1
param([ValidateSet("iniciar","detener","logs")][string]$Accion = "iniciar")
Set-Location $PSScriptRoot

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
  Write-Host "Docker no esta instalado. Ver docs/INSTALACION.md"
  exit 1
}
docker info *> $null
if ($LASTEXITCODE -ne 0) {
  Write-Host "Docker Desktop no esta corriendo. Abrelo y espera a que diga Engine running."
  exit 1
}

$envPath = Join-Path $PSScriptRoot ".env"
if (-not (Test-Path $envPath)) {
  do {
    $sec = Read-Host "Contrasena del administrador (10+ caracteres, mayusculas, minusculas y numeros)" -AsSecureString
    $pw = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
    $ok = ($pw.Length -ge 10) -and ($pw -cmatch '[A-Z]') -and ($pw -cmatch '[a-z]') -and ($pw -match '[0-9]') -and ($pw -match '^[A-Za-z0-9._@+-]+$')
    if (-not $ok) {
      Write-Host 'No cumple: 10+ caracteres con mayusculas, minusculas y numeros. Usa solo letras, numeros y . _ @ + -'
    }
  } until ($ok)
  $b = New-Object byte[] 32
  [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b)
  $key = -join ($b | ForEach-Object { $_.ToString("x2") })
  $lineas = @("SECRET_KEY=$key", "ADMIN_USER=admin", "ADMIN_PASSWORD=$pw", "DEMO_DATA=0", "RESPALDO_DESTINO=")
  [IO.File]::WriteAllText($envPath, (($lineas -join "`n") + "`n"))
  Write-Host ".env creado."
}

switch ($Accion) {
  "iniciar" {
    docker compose up -d --build
    if ($LASTEXITCODE -eq 0) { Write-Host "Listo: http://localhost:8080  (API: /api/docs)" }
  }
  "detener" { docker compose down }
  "logs"    { docker compose logs -f }
}
