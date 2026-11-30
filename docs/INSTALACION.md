# Instalación y arranque

El sistema tiene dos partes: **backend** (API en Python) y **frontend** (interfaz en Vue). Hay cuatro formas de iniciarlo; elige la que corresponda a tu equipo.

## Variables de entorno
Las lee el backend desde el archivo `.env` (que `iniciar.sh` e `iniciar.ps1` crean la primera vez; no se sube a git). `.env.example` muestra las variables disponibles.

| Variable | Descripción |
|---|---|
| `SECRET_KEY` | Clave para firmar las sesiones. Mínimo 16 caracteres; se generan 64 con `openssl rand -hex 32` |
| `ADMIN_USER` | Usuario administrador inicial (por defecto `admin`) |
| `ADMIN_PASSWORD` | Contraseña del administrador inicial (10+ caracteres, con mayúsculas, minúsculas y números) |
| `DEMO_DATA` | `1` carga datos de ejemplo; `0` no carga nada |
| `RESPALDO_DESTINO` | Ruta rsync opcional para copiar los respaldos fuera del equipo |
| `DB_PATH` | Ruta de la base SQLite. Con contenedores ya viene fijada en `/data/contrataciones.db` |

## Opción A: Linux con contenedores (Podman o Docker)

Requisitos: Podman (con `podman-compose`) o Docker con el plugin compose. No hace falta instalar Python ni Node.

```bash
git clone https://github.com/KevinAlva23/sistema-contrataciones.git
cd sistema-contrataciones
./iniciar.sh
```

La primera vez pide la contraseña del administrador. Al terminar, abre http://localhost:8080. Otros comandos:

```bash
./iniciar.sh detener   # apaga el sistema (los datos se conservan)
./iniciar.sh logs      # ver los registros
```

## Opción B: Windows con Docker Desktop

Requisitos: Git, Docker Desktop y la **virtualización activada en la BIOS** (Intel VT-x o AMD SVM). Instalación:

```powershell
winget install -e --id Git.Git
winget install -e --id Docker.DockerDesktop
```

Reinicia, abre Docker Desktop y espera a que diga **Engine running**. Después, en PowerShell:

```powershell
git config --global core.autocrlf input
git clone https://github.com/KevinAlva23/sistema-contrataciones.git
cd sistema-contrataciones
.\iniciar.ps1
```

Si PowerShell bloquea el script: `powershell -ExecutionPolicy Bypass -File .\iniciar.ps1`.
También funciona `./iniciar.sh` desde Git Bash. Abre http://localhost:8080. Para apagar: `.\iniciar.ps1 detener`.

## Opción C: Windows sin Docker (modo demostración)

Úsala si Docker no arranca (por ejemplo, la virtualización está bloqueada en la BIOS). Requisitos: Python 3.12 y Node.js.

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id OpenJS.NodeJS.LTS
```

Cierra y abre PowerShell (para que reconozca los programas nuevos). Luego:

```powershell
cd sistema-contrataciones
powershell -ExecutionPolicy Bypass -File .\scripts\dev-windows.ps1
```

El script crea el entorno virtual la primera vez, instala dependencias, abre dos ventanas (API e interfaz) y el navegador en http://localhost:5173. Entra con `admin` / `Admin12345x` (datos de ejemplo). Para apagar, cierra las dos ventanas. La base queda en `%TEMP%\contrataciones-dev.db`.

## Opción D: Linux en modo desarrollo

```bash
make instalar    # entorno virtual del backend y npm install (requiere python3-venv)
make dev-api     # terminal 1: API con recarga automática y datos de ejemplo
make dev-web     # terminal 2: interfaz en http://localhost:5173
make pruebas lint
```

## Respaldos
Con contenedores: `./respaldo.sh`, `./respaldo.sh listar` y `./respaldo.sh restaurar ARCHIVO`. Se conservan los 14 más recientes en `respaldos/`.

## Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| Podman: `short-name ... did not resolve to an alias` | No hay registro por defecto. Sin sudo: `mkdir -p ~/.config/containers && echo 'unqualified-search-registries = ["docker.io"]' > ~/.config/containers/registries.conf` |
| `make instalar` pide `python3-venv` | Instálalo (`sudo apt install python3-venv`) o usa la Opción A, que no lo necesita |
| Docker Desktop: `Virtualization is disabled in firmware` | Activa Intel VT-x / AMD SVM en la BIOS, o usa la Opción C |
| `failed to connect to the docker API ... docker_engine` | Docker Desktop no está abierto. Ábrelo y espera a **Engine running** |
| PowerShell: `la ejecución de scripts está deshabilitada` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, o usa `powershell -ExecutionPolicy Bypass -File ...`, o `npm.cmd` en vez de `npm` |
| `python` dice `no se encontró Python` | Es el acceso directo de la Microsoft Store. Desactívalo en Configuración → Aplicaciones → Configuración avanzada de aplicaciones → Alias de ejecución, y abre PowerShell nuevo |
| `./iniciar.sh` falla con `\r` en Windows | Saltos de línea de Windows. Ejecuta `git config --global core.autocrlf input`, vuelve a clonar y usa el `.gitattributes` incluido |
| No acepta la contraseña del administrador | La contraseña se define al crear la base. Si cambiaste `ADMIN_PASSWORD` después, no se actualiza. Recrea el volumen (**borra los datos**; haz un respaldo antes): `./iniciar.sh detener` y `podman volume rm contrataciones_datos` (con Docker: `docker volume rm contrataciones_datos`) |
| Los cambios de la interfaz no se ven | Caché del navegador: recarga con `Ctrl+Shift+R` |
