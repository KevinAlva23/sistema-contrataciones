<div align="center">

# Talento · Sistema de Contrataciones

**Plataforma web para gestionar el proceso de contratación: candidatos, vacantes, ofertas, portal de postulación y auditoría.**

[![CI](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/ci.yml/badge.svg)](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/ci.yml)
[![Seguridad](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/seguridad.yml/badge.svg)](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/seguridad.yml)
![Versión](https://img.shields.io/badge/versión-2.2-17673A)
![Python](https://img.shields.io/badge/Python-3.15-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Vue](https://img.shields.io/badge/Vue_3-42B883?logo=vuedotjs&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Podman | Docker](https://img.shields.io/badge/Podman_%7C_Docker-892CA0?logo=podman&logoColor=white)

</div>

---

## Contenido

- [Descripción](#descripción)
- [Características](#características)
- [Pantallas](#pantallas)
- [Portal de candidatos](#portal-de-candidatos)
- [Proceso de contratación](#proceso-de-contratación)
- [Inicio rápido](#inicio-rápido)
- [Primer acceso](#primer-acceso)
- [Contenedores](#contenedores)
- [Comandos de administración](#comandos-de-administración)
- [Roles y permisos](#roles-y-permisos)
- [Arquitectura](#arquitectura)
- [Identidad visual](#identidad-visual)
- [Privacidad y datos personales](#privacidad-y-datos-personales)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Calidad y seguridad](#calidad-y-seguridad)
- [Desarrollo](#desarrollo)
- [Respaldos](#respaldos)
- [Publicación remota con Cloudflare Tunnel](#publicación-remota-con-cloudflare-tunnel)
- [Problemas frecuentes](#problemas-frecuentes)
- [Documentación](#documentación)
- [Historial de versiones](#historial-de-versiones)
- [Limitaciones conocidas](#limitaciones-conocidas)
- [Próximos pasos](#próximos-pasos)
- [Autor](#autor)

## Descripción

**Talento** centraliza el seguimiento de candidatos desde que se registran hasta que se contratan o se rechazan. Los registra el personal, o cada candidato se postula desde su propio portal. Cada movimiento de etapa se valida en el servidor, las ofertas económicas requieren aprobación de un administrador y las acciones relevantes quedan en una bitácora de auditoría.

## Características

- **Pantalla de inicio** con indicadores, embudo por etapa, candidatos sin avance, accesos rápidos según el rol y últimos movimientos.
- **Tablero Kanban** con arrastrar y soltar, búsqueda, filtro por vacante, orden y alerta de candidatos sin avance (más de 7 días).
- **Vacantes**: alta, edición, apertura y cierre.
- **Proceso validado en el servidor**: solo se permiten las transiciones definidas; rechazar exige un motivo.
- **Ofertas con aprobación**: el reclutador solicita, el administrador aprueba, y solo entonces se puede contratar.
- **CV en PDF** por candidato (máximo 5 MB): adjuntar, reemplazar, descargar y quitar.
- **Portal de candidatos** con cuenta propia, separada de las cuentas del personal.
- **Notas de seguimiento** e historial por candidato, con autor y fecha.
- **Roles** de administrador, reclutador y auditor.
- **Bitácora de auditoría** y **reportes** del proceso.
- **Importación y exportación** de candidatos en CSV, con reporte de filas con error.
- **Privacidad**: aviso obligatorio al registrar y eliminación de datos a solicitud.
- **Seguridad**: contraseñas con bcrypt, sesiones con caducidad y revocación, límite de intentos y contenedores endurecidos.
- **Respaldos** de la base de datos y los CV, con copia opcional fuera del equipo.
- **Interfaz** en verde y gris, buscadores translúcidos con animación, tema claro y oscuro y diseño adaptable.

## Pantallas

| Pantalla | Contenido | Quién la ve |
|---|---|---|
| Inicio de sesión | Un solo formulario: con **usuario** entra el personal; con **correo**, el candidato | Todos |
| Inicio | Indicadores, embudo, pendientes y accesos rápidos | Personal (los movimientos, solo administrador y auditor) |
| Tablero | Candidatos por etapa y ficha de cada uno | Personal |
| Vacantes | Puestos y áreas | Personal (editan administrador y reclutador) |
| Reportes | Estadísticas del proceso | Administrador y auditor |
| Bitácora | Registro de acciones | Administrador y auditor |
| Usuarios | Cuentas y permisos del personal | Administrador |
| Portal | Postulación, datos propios y CV | Candidatos |

## Portal de candidatos

Desde la pantalla de acceso, **¿Buscas empleo? Crear cuenta de candidato**. El candidato puede:

- Registrarse en una vacante abierta, aceptando el aviso de privacidad.
- Ver un estado simplificado: **Recibida**, **En proceso** o **Finalizada**. No ve las etapas internas.
- Corregir su nombre y teléfono y adjuntar o reemplazar su CV, mientras el proceso siga abierto.
- Eliminar su cuenta y sus datos, confirmando con su correo y contraseña. Si hay una oferta, debe acudir a Recursos Humanos.

Un correo que el personal ya registró no puede crear cuenta en el portal, porque el sistema todavía no verifica correos.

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

Contratado y Rechazado son etapas finales. Motivos de rechazo: perfil no coincide, salario fuera de rango, sin disponibilidad, reprobó prueba técnica, declinó la oferta u otro.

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

- **Con contenedores:** usuario `admin` (configurable con `ADMIN_USER`) y la contraseña que escribes la primera vez que corres el script (10 o más caracteres, con mayúsculas, minúsculas y números). Se guarda en `.env`, que no se sube a git. El administrador se crea solo cuando la base de datos está vacía; cambiar `ADMIN_PASSWORD` después no modifica una cuenta existente.
- **Modo demostración:** usuario `admin`, contraseña `Admin12345x`, con datos de ejemplo. Es una credencial pública: no la uses en un sistema real.

## Contenedores

El sistema corre en dos contenedores sobre una red interna. Solo el frontend publica un puerto.

| | Backend | Frontend |
|---|---|---|
| **Contenedor** | `contrataciones-backend` | `contrataciones-frontend` |
| **Imagen** | `contrataciones-backend:v2` (Python 3.15 slim) | `contrataciones-frontend:v2` (nginx-unprivileged 1.31, compilada con Node 26) |
| **Función** | API FastAPI | Interfaz Vue 3 y proxy de `/api` |
| **Puerto** | 8000, solo dentro de la red interna | **8080**, publicado en el equipo |
| **Usuario** | `app` (uid 10001) | uid 101, sin privilegios |
| **Prueba de salud** | `GET /api/salud` cada 15 s | `GET /` cada 15 s |
| **Memoria y procesos** | 512 MB · 200 procesos | 128 MB · 100 procesos |
| **Arranque** | Primero | Espera a que el backend esté sano |

Compartido por ambos: sistema de archivos de solo lectura, `/tmp` en memoria, todas las capacidades de Linux eliminadas, `no-new-privileges` y reinicio automático (`unless-stopped`).

| Recurso | Nombre | Uso |
|---|---|---|
| Volumen | `contrataciones_datos` | Base de datos SQLite, y CV en `cv/`, montado en `/data` del backend |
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
| Consultar candidatos, vacantes, notas, historial y CV | ✓ | ✓ | ✓ |
| Crear y editar candidatos y vacantes | ✓ | ✓ | |
| Avanzar etapas, solicitar oferta, agregar notas | ✓ | ✓ | |
| Adjuntar y quitar CV | ✓ | ✓ | |
| Aprobar ofertas | ✓ | | |
| Eliminar candidatos | ✓ | | |
| Gestionar usuarios, revocar sesiones e importar CSV | ✓ | | |
| Exportar, consultar bitácora y reportes | ✓ | | ✓ |

Los permisos se validan en el backend, no solo en la interfaz. Las cuentas de candidato solo acceden a `/api/portal`.

Para importar CSV se usan las columnas `nombre`, `email`, `telefono`, `vacante` (título existente) y `aviso` (`si`).

## Arquitectura

- **Frontend:** Vue 3 con Vite 8, servido por nginx con CSP, X-Frame-Options, X-Content-Type-Options y otros encabezados.
- **Backend:** FastAPI con SQLModel. Valida entradas, permisos, transiciones y reglas de negocio. El portal está en `app/portal.py`.
- **Datos:** SQLite y archivos PDF en un volumen persistente.

Más detalle en [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md). La documentación interactiva de la API está en `/api/docs`.

## Identidad visual

| Qué cambiar | Dónde |
|---|---|
| Nombre, lema, descripción y logotipo | `frontend/src/marca.js` |
| Archivo del logotipo | `frontend/public/` (crear la carpeta) y su ruta en `marca.logo` |
| Colores | Variables CSS al final de `frontend/src/style.css` |

La paleta verde y gris es una decisión de diseño de este proyecto, no la identidad oficial de ninguna organización. Antes de usar el nombre o logotipo de una empresa, consigue su autorización.

## Privacidad y datos personales

- Cada candidato tiene una fecha de conservación de 730 días. **El sistema la muestra, pero no borra automáticamente al vencer.**
- Al eliminar un candidato se borran sus datos, notas, CV y cuenta del portal. La bitácora conserva el hecho, con su nombre y correo reemplazados.
- Los respaldos anteriores siguen conteniendo esos datos hasta que se descartan.

## Estructura del repositorio

```
.
├── backend/              API FastAPI (app/: main, portal, models, security) y pruebas (tests/)
├── frontend/             Interfaz Vue 3 (src/views, src/components, store.js, marca.js) y nginx.conf
├── docs/                 Instalación, arquitectura y seguridad
├── scripts/              Utilidades (dev-windows.ps1)
├── .github/              Flujos de CI y Seguridad, y Dependabot
├── docker-compose.yml    Definición de los contenedores
├── Makefile              Tareas de desarrollo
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
| **Dependencias** | Dependabot semanal, con actualizaciones agrupadas |

La rama `main` está protegida: exige los seis checks (backend, frontend, secretos, trivy y dos de CodeQL) y no admite force-push ni borrado.

El CI prueba con Python 3.12 y Node 22, mientras las imágenes usan Python 3.15 y Node 26.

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
./respaldo.sh                        # respalda base de datos y CV (.tar.gz)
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
| **v2.2** | CV en PDF; portal de candidatos con eliminación de cuenta; inicio de sesión único; pantalla de inicio con alta directa; tema verde y gris; `marca.js`; mejoras de contraste; Python 3.15, Vite 8 y dependencias al día; Dependabot agrupado y `main` protegida |
| **v2.1** | Notas de seguimiento con autor y fecha; filtros y orden en el tablero; contenedores con nombres definidos, pruebas de salud y arranque ordenado; `./iniciar.sh estado`; `npm ci`; documentación, README profesional y scripts de Windows |
| **v2.0** | Rediseño completo; seis etapas validadas en el servidor y rechazo con motivo; ofertas con aprobación del administrador; aviso de privacidad y conservación de 24 meses; revocación de sesiones; análisis estático (ruff, mypy, bandit, pip-audit, CodeQL, gitleaks, Trivy) |
| v1.28 | `SECRET_KEY` obligatoria, bloqueo por IP, endpoint `/salud`, plantilla `.env.example`, nuevo diseño visual |
| v1.23 (experimental) | PostgreSQL con Alembic; no forma parte de la versión actual (etiquetas `archivo/postgres-*`) |
| v1.21 – v1.27 | Estados de entrevista y oferta, notas, tablero con arrastrar y soltar, panel de detalle, atajos, tema manual, modo compacto e importación CSV |
| v1.13 – v1.20 | Pruebas con pytest y GitHub Actions, respaldos, exportación CSV, estadísticas, endurecimiento de contenedores, accesibilidad y Cloudflare Tunnel |
| v1.7 – v1.12 | Usuarios y roles con bcrypt y JWT, bloqueo por intentos fallidos, bitácora de auditoría y respaldos |
| v1.0 – v1.6 | Registro, edición y eliminación de candidatos, contenedores separados con volumen persistente y script de inicio |

## Limitaciones conocidas

- No se envían correos: no hay verificación de cuenta ni recuperación de contraseña.
- El personal no tiene pantalla para cambiar su propia contraseña (la API sí: `/api/cambiar-clave`).
- Los límites de intentos se guardan en memoria y se reinician con el backend.
- Detrás de un túnel o proxy, los visitantes pueden compartir la misma IP y, con ella, los límites.
- Los cambios de esquema no tienen migraciones versionadas.

## Próximos pasos

- [x] Adjuntar el CV (PDF) a cada candidato
- [x] Portal de candidatos
- [x] Pantalla de inicio
- [ ] Probar en CI las mismas versiones que las imágenes
- [ ] Migración a PostgreSQL con Alembic (referencia: etiqueta `archivo/postgres-alembic`)
- [ ] Perfil de vacante con aprobación, rúbrica de evaluación y canal de origen
- [ ] Etapas de referencias y decisión
- [ ] Borrado automático al vencer la conservación
- [ ] Verificación de correo, recuperación de contraseña y notificaciones
- [ ] Gráficas de tiempos por etapa
- [ ] Segundo factor de autenticación
- [ ] Despliegue con HTTPS y dominio propio

## Autor

**Kevin Alvarado Garduño** · [@KevinAlva23](https://github.com/KevinAlva23)
