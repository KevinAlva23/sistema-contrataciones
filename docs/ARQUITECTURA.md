# Arquitectura

```
Navegador ──► nginx (frontend, puerto 8080) ──/api──► FastAPI (backend, red interna) ──► SQLite (volumen /data)
```

- **Frontend** (`frontend/`): Vue 3 con Vite. Las pantallas están en `src/views` (Tablero, Vacantes, Reportes, Bitácora, Usuarios, Mi cuenta), los componentes en `src/components` y el estado, permisos y llamadas a la API en `src/store.js`. Los estilos están en `src/style.css`.
- **Backend** (`backend/app/`): FastAPI. `main.py` define las rutas, `models.py` las tablas y los esquemas de entrada, `security.py` el manejo de contraseñas y sesiones, `config.py` las reglas y los límites, y `db.py` la conexión.
- **Base de datos**: SQLite en el volumen `datos`. No se publica ningún puerto del backend: solo el frontend expone el 8080.

## Modelo de datos
| Tabla | Contenido |
|---|---|
| `Usuario` | Usuario, nombre, rol, hash de la contraseña, estado activo y versión de sesión |
| `Vacante` | Título, área y si está abierta |
| `Candidato` | Datos de contacto, vacante, estado, evaluación (0 a 5), notas, salario, estado de la oferta y fecha de conservación |
| `Bitacora` | Fecha, usuario, acción y candidato afectado |
| `Nota` | Notas de seguimiento por candidato, con autor y fecha |
| `Cv` | CV en PDF por candidato (nombre, tamaño, autor y fecha; el archivo vive en `cv/` del volumen de datos) |

## Etapas y transiciones
Se validan en el servidor (`TRANSICIONES` en `config.py`):

| Desde | Puede pasar a |
|---|---|
| Nuevo | Revisión de CV, Rechazado |
| Revisión de CV | Entrevista, Rechazado |
| Entrevista | Prueba técnica, Rechazado |
| Prueba técnica | Oferta, Rechazado |
| Oferta | Contratado, Rechazado |
| Contratado, Rechazado | (etapas finales) |

Rechazar exige un motivo de una lista fija. Contratar exige una **oferta aprobada** por un administrador: el reclutador solicita la aprobación y el administrador la concede.

## Roles y permisos
| Acción | Administrador | Reclutador | Auditor |
|---|:-:|:-:|:-:|
| Crear y editar candidatos, avanzar etapas, solicitar oferta | ✓ | ✓ | |
| Aprobar ofertas | ✓ | | |
| Eliminar candidatos | ✓ | | |
| Gestionar usuarios e importar CSV | ✓ | | |
| Exportar candidatos y auditoría | ✓ | | ✓ |

## Reglas de negocio y límites (`config.py`)
- Para registrar un candidato se exige confirmar el **aviso de privacidad**.
- Los datos se conservan **730 días** (24 meses) desde que se registran.
- Se marca como **sin avance** a quien lleva más de 7 días en la misma etapa.
- Las sesiones duran **8 horas**; tras **5 intentos fallidos** el acceso se bloquea **10 minutos**.
- El correo es único por candidato. Teléfono de 10 dígitos.
- La importación CSV devuelve cuántos candidatos entraron y qué filas fallaron.
- Cada acción relevante queda en la bitácora con usuario y fecha.

## API
Documentación interactiva en `/api/docs`. Rutas principales:

| Ruta | Métodos |
|---|---|
| `/api/salud`, `/api/config` | GET |
| `/api/login`, `/api/yo`, `/api/cambiar-clave` | POST / GET / POST |
| `/api/usuarios`, `/api/usuarios/{id}`, `/api/usuarios/{id}/cerrar-sesiones` | GET y POST / PATCH y DELETE / POST |
| `/api/vacantes`, `/api/vacantes/{id}` | GET y POST / PATCH |
| `/api/candidatos` | GET y POST |
| `/api/candidatos/{id}` | PATCH y DELETE |
| `/api/candidatos/{id}/avanzar`, `/solicitar-oferta`, `/aprobar-oferta` | POST |
| `/api/candidatos/{id}/historial` | GET |
| `/api/candidatos/{id}/notas` | GET y POST |
| `/api/candidatos/{id}/cv`, `/cv/info` | POST y GET y DELETE / GET |
| `/api/candidatos/exportar`, `/api/candidatos/importar` | GET / POST |
| `/api/bitacora`, `/api/estadisticas` | GET |

## Contenedores
`docker-compose.yml` define el backend y el frontend con medidas de endurecimiento: usuarios sin privilegios, sistema de archivos de solo lectura, `cap_drop: ALL`, `no-new-privileges`, límites de memoria y una red interna.
