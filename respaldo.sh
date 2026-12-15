#!/usr/bin/env bash
# Uso: ./respaldo.sh | ./respaldo.sh listar | ./respaldo.sh restaurar ARCHIVO
# Un respaldo (.tar.gz) incluye la base de datos y los CV (PDF). También restaura .db antiguos.
set -euo pipefail
cd "$(dirname "$0")"
if command -v podman >/dev/null; then RT=podman; else RT=docker; fi
mkdir -p respaldos

BE=$($RT ps --format '{{.Names}}' | grep -E '^contrataciones[-_]backend' | head -1 || true)
[ -n "$BE" ] || { echo "El backend no está corriendo."; exit 1; }

PY='
import os, sqlite3, tarfile
src = sqlite3.connect("/data/contrataciones.db")
dst = sqlite3.connect("/tmp/r.db")
src.backup(dst)
dst.close()
with tarfile.open("/tmp/r.tar.gz", "w:gz") as t:
    t.add("/tmp/r.db", arcname="contrataciones.db")
    if os.path.isdir("/data/cv"):
        t.add("/data/cv", arcname="cv")
'

case "${1:-crear}" in
  crear)
    A="respaldos/contrataciones-$(date +%Y%m%d-%H%M%S).tar.gz"
    $RT exec "$BE" rm -f /tmp/r.db /tmp/r.tar.gz
    $RT exec "$BE" python -c "$PY"
    $RT exec "$BE" cat /tmp/r.tar.gz > "$A"
    $RT exec "$BE" rm -f /tmp/r.db /tmp/r.tar.gz
    LISTA=$(tar -tzf "$A" 2>/dev/null || true)
    gzip -t "$A" && grep -qx 'contrataciones.db' <<<"$LISTA" \
      || { rm -f "$A"; echo "El respaldo salió dañado y se descartó."; exit 1; }
    ls -1t respaldos/*.tar.gz | tail -n +15 | xargs -r rm --
    echo "Respaldo creado: $A ($(tar -tzf "$A" | grep -c '^cv/.*\.pdf$') CV)"
    # Copia fuera del equipo si defines RESPALDO_DESTINO en .env
    DEST=$(grep -E '^RESPALDO_DESTINO=' .env 2>/dev/null | cut -d= -f2- || true)
    if [ -n "$DEST" ]; then rsync -a "$A" "$DEST" && echo "Copiado a $DEST"; fi ;;
  listar) ls -lh respaldos ;;
  restaurar)
    F="${2:?Indica el archivo, p. ej. respaldos/contrataciones-2026....tar.gz}"
    [ -f "$F" ] || { echo "No existe $F"; exit 1; }
    F=$(realpath "$F")
    read -rp "Esto reemplaza la base y los CV actuales. ¿Continuar? (si/no) " r; [ "$r" = si ] || exit 1
    echo "Guardando primero una copia del estado actual..."
    "$0" crear
    $RT stop "$BE"
    $RT run --rm --network none -v contrataciones_datos:/data -v "$F":/r:ro \
      docker.io/library/python:3.12-slim sh -c '
        set -e
        rm -f /data/contrataciones.db-wal /data/contrataciones.db-shm
        case "'"$F"'" in
          *.tar.gz)
            mkdir /w && tar -xzf /r -C /w
            cp /w/contrataciones.db /data/contrataciones.db
            rm -rf /data/cv
            [ -d /w/cv ] && cp -r /w/cv /data/cv || true ;;
          *.db) cp /r /data/contrataciones.db ;;
          *) echo "Formato no reconocido"; exit 1 ;;
        esac
        chown -R 10001 /data'
    $RT start "$BE" && echo "Restaurado." ;;
  *) echo "Uso: $0 [crear|listar|restaurar ARCHIVO]"; exit 1 ;;
esac
