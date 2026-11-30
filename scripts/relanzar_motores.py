#!/usr/bin/env python3
"""Relanza los motores diarios que GitHub no haya arrancado a su hora.

GitHub a veces retrasa o se salta las tareas programadas. El Guardián (que pasa
cada 4 horas) ejecuta este script: si un motor no ha corrido hoy a su hora,
lo lanza él mismo. Así nunca se queda un día sin web mejorada ni sin redes.
"""
import datetime as dt
import json
import os
import time
import urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "ivanjalda/DAZ-Premium-Fit-Performance")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
API = f"https://api.github.com/repos/{REPO}"
MARGEN_MIN = 45  # minutos de cortesía antes de relanzar

# archivo -> horas UTC (hora, minuto) a las que debe haber corrido
MOTORES = {
    "engine.yml": [(6, 0)],
    "social.yml": [(6, 23)],
    "daz_update.yml": [(7, 0)],
    "mejora.yml": [(7, 43)],
    "social-publish.yml": [(9, 17), (14, 47)],
    "revision.yml": [(19, 0)],
}


def gh(method: str, path: str, body: dict | None = None):
    req = urllib.request.Request(
        API + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "daz-guardian"})
    with urllib.request.urlopen(req, timeout=30) as r:
        txt = r.read().decode() or "{}"
        return json.loads(txt)


def main() -> None:
    if not TOKEN:
        print("Sin GITHUB_TOKEN: no se puede relanzar")
        return
    ahora = dt.datetime.now(dt.timezone.utc)
    hoy = ahora.strftime("%Y-%m-%d")
    lanzados = []
    for wf, horas in MOTORES.items():
        debidas = sum(1 for h, m in horas
                      if ahora >= ahora.replace(hour=h, minute=m, second=0, microsecond=0) + dt.timedelta(minutes=MARGEN_MIN))
        if not debidas:
            continue
        try:
            runs = gh("GET", f"/actions/workflows/{wf}/runs?created=>={hoy}&per_page=50").get("workflow_runs", [])
        except Exception as e:
            print(f"{wf}: no se pudo consultar ({e})")
            continue
        hechas = sum(1 for r in runs if r.get("event") in ("schedule", "workflow_dispatch"))
        if hechas < debidas:
            try:
                gh("POST", f"/actions/workflows/{wf}/dispatches", {"ref": "main"})
                lanzados.append(wf)
                time.sleep(75)  # uno detrás de otro, para que no choquen al guardar
                print(f"{wf}: tocaban {debidas}, iban {hechas} -> relanzado")
            except Exception as e:
                print(f"{wf}: no se pudo relanzar ({e})")
        else:
            print(f"{wf}: al día ({hechas}/{debidas})")
    if not lanzados:
        return
    os.makedirs("data", exist_ok=True)
    with open("data/motores_relanzados.json", "w", encoding="utf-8") as f:
        json.dump({"fecha": ahora.isoformat(timespec="minutes"), "relanzados": lanzados}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
