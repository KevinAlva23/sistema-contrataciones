<div align="center">

# Talento · Sistema de Contrataciones

**Plataforma web para gestionar el proceso de contratación: candidatos, vacantes, ofertas y auditoría.**

[![CI](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/ci.yml/badge.svg)](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/ci.yml)
[![Seguridad](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/seguridad.yml/badge.svg)](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/seguridad.yml)
![Versión](https://img.shields.io/badge/versión-2.1-315B7D)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Vue](https://img.shields.io/badge/Vue_3-42B883?logo=vuedotjs&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Podman | Docker](https://img.shields.io/badge/Podman_%7C_Docker-892CA0?logo=podman&logoColor=white)

</div>

---

## Contenido

- [Descripción](#descripción)
- [Características](#características)
- [Proceso de contratación](#proceso-de-contratación)
- [Inicio rápido](#inicio-rápido)
- [Primer acceso](#primer-acceso)
- [Contenedores](#contenedores)
- [Comandos de administración](#comandos-de-administración)
- [Roles y permisos](#roles-y-permisos)
- [Arquitectura](#arquitectura)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Calidad y seguridad](#calidad-y-seguridad)
- [Desarrollo](#desarrollo)
- [Respaldos](#respaldos)
- [Publicación remota con Cloudflare Tunnel](#publicación-remota-con-cloudflare-tunnel)
- [Problemas frecuentes](#problemas-frecuentes)
- [Documentación](#documentación)
- [Historial de versiones](#historial-de-versiones)
- [Próximos pasos](#próximos-pasos)
- [Autor](#autor)

## Descripción

**Talento** centraliza el seguimiento de candidatos desde que se registran hasta que se contratan o se rechazan. Cada movimiento se valida en el servidor, las ofertas económicas requieren aprobación de un administrador y todas las acciones relevantes quedan registradas en una bitácora de auditoría.

## Características

- **Tablero Kanban** con arrastrar y soltar entre etapas, búsqueda, filtro por vacante, orden y alerta de candidatos sin avance.
- **Proceso validado en el servidor**: solo se permiten las transiciones definidas; rechazar exige un motivo.
- **Ofertas con aprobación**: el reclutador solicita, el administrador aprueba, y solo entonces se puede contratar.
- **Notas de seguimiento** por candidato, con autor y fecha.
- **Roles** de administrador, reclutador y auditor, con permisos distintos.
- **Bitácora de auditoría** de acciones por usuario y por candidato.
- **Reportes y estadísticas** del proceso, con conversión de candidatos a contratados.
- **Importación y exportación** de candidatos en CSV, con reporte de errores por fila.
- **Privacidad**: aviso de privacidad obligatorio al registrar y conservación de datos por 24 meses.
- **Seguridad**: contraseñas con bcrypt, sesiones con caducidad y revocación, bloqueo tras intentos fallidos y contenedores endurecidos.
- **Respaldos** de la base de datos con copia opcional fuera del equipo.
- **Accesibilidad e interfaz**: navegación por teclado, tema claro y oscuro, y diseño adaptable a celular.

## Proceso de contratación

```mermaid
stateDiagram-v2
    direction LR
    state "Revisión de CV" as Revision
    state "Prueba técnica" as Tecnica
    [*] --> Nuevo
    Nuevo --> Revision
    Revision --> Entrevista
    Entrevista --> Tecnica
    Tecnica --> Oferta
    Oferta --> Contratado: oferta aprobada
    Contratado --> [*]
    Nuevo --> Rechazado
    Revision --> Rechazado
    Entrevista --> Rechazado
    Tecnica --> Rechazado
    Oferta --> Rechazado
    Rechazado --> [*]
```

## Inicio rápido

| Equipo | Qué necesitas | Comando |
|---|---|---|
| **Linux** | Podman o Docker | `./iniciar.sh` |
| **Windows con Docker** | Docker Desktop (virtualización activada en la BIOS) | `.\iniciar.ps1` |
| **Windows sin Docker** | Python 3.12 y Node.js | `.\scripts\dev-windows.ps1` (modo demostración) |

```bash
git clone https://github.com/KevinAlva23/sistema-contrataciones.git
cd sistema-contrataciones
./iniciar.sh
```

La primera vez, el script pide la contraseña del administrador y crea el archivo `.env`. Después construye las imágenes, arranca los contenedores y espera a que el sistema responda.

Con contenedores, el sistema queda en **http://localhost:8080** y la documentación de la API en `/api/docs`.
Con el modo demostración, la interfaz queda en **http://localhost:5173**.

> Si PowerShell bloquea los scripts: `powershell -ExecutionPolicy Bypass -File .\iniciar.ps1`.
> Pasos detallados en [docs/INSTALACION.md](docs/INSTALACION.md).

## Primer acceso

- **Con contenedores:** usuario `admin` y la contraseña que escribes la primera vez que corres el script (10 o más caracteres, con mayúsculas, minúsculas y números). Se guarda en `.env`, que no se sube a git. El administrador se crea solo cuando la base de datos está vacía; cambiar `ADMIN_PASSWORD` después no modifica una cuenta existente.
- **Modo demostración:** usuario `admin`, contraseña `Admin12345x`, con datos de ejemplo. Es una credencial pública: no la uses en un sistema real.

## Contenedores

El sistema corre en dos contenedores sobre una red interna. Solo el frontend publica un puerto.

| | Backend | Frontend |
|---|---|---|
| **Contenedor** | `contrataciones-backend` | `contrataciones-frontend` |
| **Imagen** | `contrataciones-backend:v2` (Python 3.12 slim) | `contrataciones-frontend:v2` (nginx-unprivileged 1.27, compilada con Node 22) |
| **Función** | API FastAPI | Interfaz Vue 3 y proxy de `/api` |
| **Puerto** | 8000, solo dentro de la red interna | **8080**, publicado en el equipo |
| **Usuario** | `app` (uid 10001) | uid 101, sin privilegios |
| **Prueba de salud** | `GET /api/salud` cada 15 s | `GET /` cada 15 s |
| **Memoria y procesos** | 512 MB · 200 procesos | 128 MB · 100 procesos |
| **Arranque** | Primero | Espera a que el backend esté sano |

Compartido por ambos: sistema de archivos de solo lectura, `/tmp` en memoria, todas las capacidades de Linux eliminadas, `no-new-privileges` y reinicio automático (`unless-stopped`).

| Recurso | Nombre | Uso |
|---|---|---|
| Volumen | `contrataciones_datos` | Base de datos SQLite, montado en `/data` del backend |
| Red | `contrataciones_interna` | Comunicación entre los dos contenedores |

Los datos viven en el volumen: se conservan al detener, reconstruir o eliminar los contenedores.

```mermaid
flowchart LR
    U[Navegador] -->|:8080| F["contrataciones-frontend<br/>nginx · Vue 3"]
    F -->|/api| B["contrataciones-backend<br/>FastAPI :8000"]
    B --> V[("contrataciones_datos<br/>SQLite · /data")]
    subgraph red["Red contrataciones_interna"]
    F
    B
    end
```

## Comandos de administración

```bash
./iniciar.sh            # construye, arranca y espera a que el sistema responda
./iniciar.sh estado     # contenedores, salud y respuesta de la API
./iniciar.sh logs       # registros en vivo
./iniciar.sh detener    # apaga el sistema (los datos se conservan)
```

Con Podman o Docker directamente:

```bash
podman ps                                   # contenedores y su salud
podman logs -f contrataciones-backend       # registros del backend
podman logs -f contrataciones-frontend      # registros del frontend
podman volume ls                            # volúmenes
curl -fsS http://localhost:8080/api/salud   # {"estado":"ok"}
```

Con Docker, reemplaza `podman` por `docker`. En Windows: `.\iniciar.ps1 [iniciar|detener|logs]`.

## Roles y permisos

| Acción | Administrador | Reclutador | Auditor |
|---|:-:|:-:|:-:|
| Consultar candidatos, vacantes y notas | ✓ | ✓ | ✓ |
| Crear y editar candidatos, avanzar etapas, solicitar oferta, agregar notas | ✓ | ✓ | |
| Aprobar ofertas | ✓ | | |
| Eliminar candidatos | ✓ | | |
| Gestionar usuarios e importar CSV | ✓ | | |
| Exportar candidatos y consultar la bitácora | ✓ | | ✓ |

Los permisos se validan en el backend, no solo en la interfaz.

## Arquitectura

- **Frontend:** Vue 3 con Vite, servido por nginx con encabezados de seguridad (CSP, X-Frame-Options, X-Content-Type-Options).
- **Backend:** FastAPI con SQLModel. Valida entradas, permisos, transiciones y reglas de negocio.
- **Datos:** SQLite en un volumen persistente.

Modelo de datos, reglas, límites y rutas de la API en [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md). La documentación interactiva de la API está en `/api/docs`.

## Estructura del repositorio

```
.
├── backend/              API FastAPI (app/) y pruebas (tests/)
├── frontend/             Interfaz Vue 3 (src/views, src/components, src/store.js) y nginx.conf
├── docs/                 Instalación, arquitectura y seguridad
├── scripts/              Utilidades (dev-windows.ps1)
├── .github/workflows/    Análisis estático: CI y Seguridad
├── docker-compose.yml    Definición de los contenedores
├── iniciar.sh            Arranque en Linux (iniciar, estado, logs, detener)
├── iniciar.ps1           Arranque en Windows con Docker
└── respaldo.sh           Respaldos de la base de datos
```

## Calidad y seguridad

Cada cambio pasa por análisis automáticos en GitHub Actions:

| Flujo | Herramientas |
|---|---|
| **CI** | ruff, mypy, bandit, pip-audit y pytest con cobertura (backend); eslint, build y npm audit (frontend) |
| **Seguridad** | CodeQL (Python y JavaScript), gitleaks (secretos) y Trivy (dependencias, Dockerfiles y compose) |
| **Dependencias** | Dependabot con revisión semanal |

Las pruebas y el CI no usan claves fijas: se generan en cada ejecución. Cómo reproducirlo en tu equipo: [docs/SEGURIDAD.md](docs/SEGURIDAD.md).

## Desarrollo

```bash
make instalar    # entorno virtual del backend y npm install
make dev-api     # terminal 1: API con recarga automática y datos de ejemplo
make dev-web     # terminal 2: interfaz en http://localhost:5173
make pruebas lint
```

`make instalar` requiere `python3-venv`. En Windows usa `scripts\dev-windows.ps1`.

## Respaldos

```bash
./respaldo.sh                        # crea un respaldo
./respaldo.sh listar                 # lista los respaldos
./respaldo.sh restaurar ARCHIVO      # restaura uno
```

Se conservan los 14 más recientes en `respaldos/`, carpeta que no se sube a GitHub porque puede contener datos personales. Define `RESPALDO_DESTINO` en `.env` para copiar cada respaldo fuera del equipo (rsync). Prueba periódicamente la restauración.

## Publicación remota con Cloudflare Tunnel

Permite abrir el sistema desde otro dispositivo mediante una dirección HTTPS temporal, sin abrir puertos en el router.

Instalar `cloudflared` sin permisos de administrador (Linux AMD64):

```bash
mkdir -p ~/.local/bin
curl -L -C - --retry 10 -o ~/.local/bin/cloudflared \
  https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64
chmod +x ~/.local/bin/cloudflared
```

Con el sistema en marcha (`./iniciar.sh estado`), abrir el túnel:

```bash
~/.local/bin/cloudflared tunnel --url http://localhost:8080          # en primer plano
nohup ~/.local/bin/cloudflared tunnel --url http://localhost:8080 > ~/tunel.log 2>&1 &   # en segundo plano
grep -o "https://[a-z0-9-]*\.trycloudflare\.com" ~/tunel.log | head -1   # ver la dirección
pkill cloudflared                                                    # cerrar el túnel
```

Consideraciones:
- La dirección `trycloudflare.com` es temporal y cambia con cada túnel.
- El equipo debe seguir encendido y con la aplicación activa en el puerto 8080.
- El túnel aporta HTTPS, pero no reemplaza los controles de seguridad de la aplicación.
- No publiques información real en una demostración. Para una dirección permanente se necesita un túnel administrado y un dominio.

## Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| El puerto 8080 está ocupado | Hay otro contenedor o proceso usándolo. Revisa con `ss -ltnp \| grep 8080` y `podman ps -a` |
| `./iniciar.sh detener` no encuentra contenedores | Quedaron contenedores con nombres anteriores (`contrataciones_backend_1`). Elimínalos con `podman rm -f` y vuelve a iniciar; el volumen de datos se conserva |
| Un contenedor sale `unhealthy` | Revisa `podman logs contrataciones-backend` y `./iniciar.sh estado` |
| Podman: `short-name ... did not resolve to an alias` | Sin sudo: `mkdir -p ~/.config/containers && echo 'unqualified-search-registries = ["docker.io"]' > ~/.config/containers/registries.conf` |
| Docker Desktop: `Virtualization is disabled in firmware` | Activa Intel VT-x o AMD SVM en la BIOS, o usa el modo sin Docker |
| No acepta la contraseña del administrador | Se define al crear la base; recrearla borra los datos (haz un respaldo antes) |
| La interfaz se ve desactualizada | Recarga sin caché con `Ctrl+Shift+R` |

Más soluciones en [docs/INSTALACION.md](docs/INSTALACION.md).

## Documentación

| Documento | Contenido |
|---|---|
| [docs/INSTALACION.md](docs/INSTALACION.md) | Instalación en Linux y Windows, variables de entorno y solución de problemas |
| [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md) | Capas, modelo de datos, reglas de negocio y rutas de la API |
| [docs/SEGURIDAD.md](docs/SEGURIDAD.md) | Medidas de seguridad y análisis estático |

## Historial de versiones

| Versión | Cambios |
|---|---|
| **v2.1** | Notas de seguimiento con autor y fecha; filtros y orden en el tablero; contenedores con nombres definidos, pruebas de salud y arranque ordenado; `./iniciar.sh estado`; `npm ci`; documentación, README profesional y scripts de Windows |
| **v2.0** | Rediseño completo; seis etapas validadas en el servidor y rechazo con motivo; ofertas con aprobación del administrador; aviso de privacidad y conservación de 24 meses; revocación de sesiones; análisis estático (ruff, mypy, bandit, pip-audit, CodeQL, gitleaks, Trivy) |
| v1.28 | `SECRET_KEY` obligatoria, bloqueo por IP, endpoint `/salud`, plantilla `.env.example`, nuevo diseño visual |
| v1.21 – v1.27 | Estados de entrevista y oferta, notas, tablero con arrastrar y soltar, panel de detalle, atajos, tema manual, modo compacto e importación CSV |
| v1.13 – v1.20 | Pruebas con pytest y GitHub Actions, respaldos, exportación CSV, estadísticas, endurecimiento de contenedores, accesibilidad y Cloudflare Tunnel |
| v1.7 – v1.12 | Usuarios y roles con bcrypt y JWT, bloqueo por intentos fallidos, bitácora de auditoría y respaldos |
| v1.0 – v1.6 | Registro, edición y eliminación de candidatos, contenedores separados con volumen persistente y script de inicio |

## Próximos pasos

- [x] Adjuntar el CV (PDF) a cada candidato
- [ ] Notificaciones por correo al cambiar de etapa
- [ ] Gráficas de tiempos por etapa en los reportes
- [ ] Migración a PostgreSQL con Alembic (en la rama `postgres-alembic`)
- [ ] Segundo factor de autenticación
- [ ] Despliegue con HTTPS y dominio propio

## Autor

**Kevin Alvarado Garduño** · [@KevinAlva23](https://github.com/KevinAlva23)
