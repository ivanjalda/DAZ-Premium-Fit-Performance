#!/usr/bin/env bash
# Guarda los cambios de un motor sin chocar con otros motores que guardan a la vez.
# Uso: bash scripts/guardar.sh "mensaje"
set -u
git commit -m "$1" || exit 0
for i in 1 2 3 4 5 6 7 8; do
  if git pull --rebase --autostash -X theirs origin main && git push origin HEAD:main; then
    echo "Guardado al intento $i"; exit 0
  fi
  git rebase --abort 2>/dev/null || true
  sleep $((i * 8))
done
echo "No se pudo guardar tras 8 intentos"; exit 1
