<div align="center">

# Talento · Sistema de Contrataciones

**Plataforma web para gestionar el proceso de contratación: candidatos, vacantes, ofertas y auditoría.**

[![CI](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/ci.yml/badge.svg)](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/ci.yml)
[![Seguridad](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/seguridad.yml/badge.svg)](https://github.com/KevinAlva23/sistema-contrataciones/actions/workflows/seguridad.yml)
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
- [Roles y permisos](#roles-y-permisos)
- [Arquitectura](#arquitectura)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Calidad y seguridad](#calidad-y-seguridad)
- [Desarrollo](#desarrollo)
- [Respaldos](#respaldos)
- [Documentación](#documentación)
- [Próximos pasos](#próximos-pasos)
- [Autor](#autor)

## Descripción

**Talento** centraliza el seguimiento de candidatos desde que se registran hasta que se contratan o se rechazan. Cada movimiento se valida en el servidor, las ofertas económicas requieren aprobación de un administrador y todas las acciones relevantes quedan registradas en una bitácora de auditoría.

## Características

- **Tablero Kanban** con arrastrar y soltar entre etapas, búsqueda, filtro por vacante, orden y alerta de candidatos sin avance.
- **Proceso validado en el servidor**: solo se permiten las transiciones definidas; rechazar exige un motivo.
- **Ofertas con aprobación**: el reclutador solicita, el administrador aprueba, y solo entonces se puede contratar.
- **Roles** de administrador, reclutador y auditor, con permisos distintos.
- **Bitácora de auditoría** de acciones por usuario y por candidato.
- **Reportes y estadísticas** del proceso, con conversión de candidatos a contratados.
- **Importación y exportación** de candidatos en CSV, con reporte de errores por fila.
- **Privacidad**: aviso de privacidad obligatorio al registrar y conservación de datos por 24 meses.
- **Seguridad**: contraseñas con bcrypt, sesiones con caducidad, bloqueo tras intentos fallidos y contenedores endurecidos.
- **Respaldos** de la base de datos con copia opcional fuera del equipo.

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

Con contenedores, el sistema queda en **http://localhost:8080** y la documentación de la API en `/api/docs`.
Con el modo demostración, la interfaz queda en **http://localhost:5173**.

Para apagarlo: `./iniciar.sh detener` o `.\iniciar.ps1 detener`.

> Si PowerShell bloquea los scripts: `powershell -ExecutionPolicy Bypass -File .\iniciar.ps1`.
> Pasos detallados y solución de errores comunes en [docs/INSTALACION.md](docs/INSTALACION.md).

## Primer acceso

- **Con contenedores:** usuario `admin` y la contraseña que escribes la primera vez que corres el script (10 o más caracteres, con mayúsculas, minúsculas y números). Se guarda en `.env`, que no se sube a git.
- **Modo demostración:** usuario `admin`, contraseña `Admin12345x`, con datos de ejemplo. Es una credencial pública: no la uses en un sistema real.

## Roles y permisos

| Acción | Administrador | Reclutador | Auditor |
|---|:-:|:-:|:-:|
| Crear y editar candidatos, avanzar etapas, solicitar oferta | ✓ | ✓ | |
| Aprobar ofertas | ✓ | | |
| Eliminar candidatos | ✓ | | |
| Gestionar usuarios e importar CSV | ✓ | | |
| Exportar candidatos y consultar auditoría | ✓ | | ✓ |

## Arquitectura

```mermaid
flowchart LR
    U[Navegador] -->|:8080| N[nginx<br/>frontend Vue 3]
    N -->|/api| A[FastAPI<br/>backend]
    A --> D[(SQLite<br/>volumen /data)]
    subgraph Red interna de contenedores
    N
    A
    D
    end
```

- **Frontend:** Vue 3 con Vite, servido por nginx sin privilegios.
- **Backend:** FastAPI con SQLModel. No expone puertos hacia fuera: solo el frontend publica el 8080.
- **Datos:** SQLite en un volumen persistente.

Más detalle en [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md).

## Estructura del repositorio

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

Se conservan los 14 más recientes. Define `RESPALDO_DESTINO` en `.env` para copiar cada respaldo fuera del equipo (rsync).

## Documentación

| Documento | Contenido |
|---|---|
| [docs/INSTALACION.md](docs/INSTALACION.md) | Instalación en Linux y Windows, variables de entorno y solución de problemas |
| [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md) | Capas, modelo de datos, reglas de negocio y rutas de la API |
| [docs/SEGURIDAD.md](docs/SEGURIDAD.md) | Medidas de seguridad y análisis estático |

## Próximos pasos

- [ ] Historial de notas por candidato, con autor y fecha
- [ ] Adjuntar el CV (PDF) a cada candidato
- [ ] Notificaciones por correo al cambiar de etapa
- [ ] Gráficas de tiempos por etapa en los reportes
- [ ] Despliegue con HTTPS

## Autor

**Kevin Alva** · [@KevinAlva23](https://github.com/KevinAlva23)
EOF+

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

Se conservan los 14 más recientes. Define `RESPALDO_DESTINO` en `.env` para copiar cada respaldo fuera del equipo (rsync).

## Documentación

| Documento | Contenido |
|---|---|
| [docs/INSTALACION.md](docs/INSTALACION.md) | Instalación en Linux y Windows, variables de entorno y solución de problemas |
| [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md) | Capas, modelo de datos, reglas de negocio y rutas de la API |
| [docs/SEGURIDAD.md](docs/SEGURIDAD.md) | Medidas de seguridad y análisis estático |

## Próximos pasos

- [ ] Historial de notas por candidato, con autor y fecha
- [ ] Adjuntar el CV (PDF) a cada candidato
- [ ] Notificaciones por correo al cambiar de etapa
- [ ] Gráficas de tiempos por etapa en los reportes
- [ ] Despliegue con HTTPS

## Autor

**Kevin Alva** · [@KevinAlva23](https://github.com/KevinAlva23)
