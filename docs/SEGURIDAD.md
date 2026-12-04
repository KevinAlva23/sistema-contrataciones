# Seguridad y análisis estático

## Medidas del sistema
- Contraseñas con bcrypt y sesiones firmadas (JWT) que caducan a las 8 horas; se pueden invalidar con «cerrar sesiones».
- Bloqueo temporal tras 5 intentos fallidos de acceso.
- Validación de entradas (correo, teléfono, longitudes) en el servidor.
- Contenedores sin privilegios, de solo lectura y con capacidades eliminadas. El backend no es accesible desde fuera.
- Los errores de validación no devuelven detalles internos de las excepciones.
- `.env`, las bases `*.db` y los respaldos están en `.gitignore`: nunca se suben al repositorio.

## Chequeos automáticos (GitHub Actions)
| Flujo | Herramienta | Qué revisa |
|---|---|---|
| CI backend | ruff | Estilo y errores comunes de Python |
| CI backend | mypy | Tipos |
| CI backend | bandit | Problemas de seguridad en el código |
| CI backend | pip-audit | Vulnerabilidades en dependencias de Python |
| CI backend | pytest | Pruebas, con reporte de cobertura |
| CI frontend | eslint, build, npm audit | Calidad del código, compilación y dependencias (sin las de desarrollo) |
| Seguridad | gitleaks | Secretos escritos en el código o en el historial |
| Seguridad | Trivy | Dependencias, Dockerfiles y compose |
| Seguridad | CodeQL (Python y JavaScript) | Análisis de vulnerabilidades en el código |

Dependabot propone actualizaciones de dependencias cada semana.

## Reproducirlo en tu equipo
Backend, en un contenedor con Python 3.12 (no instala nada en tu sistema):

```bash
podman run --rm -v ./backend:/work:Z -w /work docker.io/library/python:3.12-slim sh -c '
pip install -r requirements-dev.txt
ruff check . && mypy app && bandit -q -r app -c pyproject.toml && pip-audit -r requirements.txt && pytest'
```

Con Docker, cambia `podman` por `docker`. Con Python local: `make lint pruebas`. Frontend:

```bash
cd frontend
npm ci && npm run lint && npm run build && npm audit --omit=dev --audit-level=high
```

## Secretos de prueba
Las pruebas y el CI no usan claves fijas: `tests/conftest.py` genera una aleatoria en cada corrida y el CI usa el hash del commit. Por eso gitleaks no encuentra secretos reales.
El archivo `.gitleaksignore` contiene las huellas de claves de prueba antiguas que quedaron en el historial. Son falsas, y se ignoran para que el análisis de pull requests no las marque de nuevo.

## Recomendaciones para producción
- Genera una `SECRET_KEY` propia (`openssl rand -hex 32`) y una contraseña de administrador robusta. No uses el modo demostración.
- Pon el sistema detrás de HTTPS (proxy inverso).
- Programa respaldos con `respaldo.sh` y define `RESPALDO_DESTINO` para guardarlos fuera del equipo.
- Mantén actualizadas las imágenes base y las dependencias.
