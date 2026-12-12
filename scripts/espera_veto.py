#!/usr/bin/env python3
"""Dice cuántos segundos faltan para que acabe el plazo de «🚫 No publicar» de la publicación en espera.
Imprime -1 si no hay ninguna publicación en espera (no hay nada que lanzar). Máximo 2 h 15 min."""
import datetime
import json
import sys


def segundos(cola, ahora):
    finales = []
    for e in cola.values():
        if e.get("estado") == "en_espera" and e.get("publicar_desde"):
            try:
                finales.append(datetime.datetime.fromisoformat(e["publicar_desde"]))
            except ValueError:
                pass
    if not finales:
        return -1
    falta = (min(finales) - ahora).total_seconds() + 120  # 2 minutos de margen
    return int(max(0, min(falta, 8100)))


if __name__ == "__main__":
    try:
        cola = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "social/cola.json", encoding="utf-8"))
    except (OSError, ValueError):
        cola = {}
    print(segundos(cola, datetime.datetime.now(datetime.timezone.utc)))
