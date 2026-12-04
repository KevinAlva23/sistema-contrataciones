#!/usr/bin/env bash
# Uso: ./iniciar.sh [iniciar|detener|logs|estado]
set -euo pipefail
cd "$(dirname "$0")"
if command -v podman >/dev/null; then C="podman compose"; else C="docker compose"; fi

if [ ! -f .env ]; then
  read -rsp "Contraseña del administrador (10+ caracteres, mayúsculas, minúsculas y números): " pw; echo
  cat > .env <<ENV
SECRET_KEY=$(openssl rand -hex 32)
ADMIN_USER=admin
ADMIN_PASSWORD=$pw
DEMO_DATA=0
RESPALDO_DESTINO=
ENV
  chmod 600 .env
fi

esperar() {
  printf "Esperando a que el sistema responda"
  for _ in $(seq 1 40); do
    if curl -fsS http://localhost:8080/api/salud >/dev/null 2>&1; then echo " listo."; return 0; fi
    printf "."; sleep 2
  done
  echo; echo "No respondio a tiempo. Revisa: ./iniciar.sh logs"; return 1
}

case "${1:-iniciar}" in
  iniciar) $C up -d --build && esperar && echo "Listo: http://localhost:8080  (API: /api/docs)" ;;
  detener) $C down ;;
  logs) $C logs -f ;;
  estado)
    $C ps
    if curl -fsS http://localhost:8080/api/salud; then echo; echo "API: responde"; else echo "API: no responde"; fi ;;
  *) echo "Uso: $0 [iniciar|detener|logs|estado]"; exit 1 ;;
esac
