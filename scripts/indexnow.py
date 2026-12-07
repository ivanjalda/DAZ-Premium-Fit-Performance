#!/usr/bin/env python3
"""Avisa gratis a Bing (y a los buscadores con IndexNow: Bing, Yandex, Seznam, Naver) de las
páginas nuevas o cambiadas de dazperformance.com, para que el cliente de EE. UU. las encuentre antes.
Sin cuenta: la llave es pública por diseño y está en la raíz de la web (<llave>.txt).
Como mucho una vez al día; guarda lo enviado en data/indexnow.json.
Uso: python scripts/indexnow.py [--seco] [--forzar]"""
import datetime
import glob
import json
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://dazperformance.com"
HOST = "dazperformance.com"
ESTADO = os.path.join(ROOT, "data", "indexnow.json")


def hoy():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")


def llave(root=ROOT):
    for f in sorted(glob.glob(os.path.join(root, "*.txt"))):
        nombre = os.path.basename(f)[:-4]
        if re.fullmatch(r"[0-9a-f]{32}", nombre) and open(f, encoding="utf-8").read().strip() == nombre:
            return nombre
    return None


def urls_del_mapa(root=ROOT):
    try:
        xml = open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read()
    except OSError:
        return []
    return [u for u in re.findall(r"<loc>([^<]+)</loc>", xml) if u.startswith(SITE)]


def cargar():
    try:
        return json.load(open(ESTADO, encoding="utf-8"))
    except Exception:
        return {"fecha": "", "enviadas": []}


def preparar(st, todas):
    """Primera vez: todas. Después: solo las nuevas (o todas si no hay nuevas, para refrescar)."""
    ya = set(st.get("enviadas", []))
    nuevas = [u for u in todas if u not in ya]
    return (nuevas or todas)[:10000]


def main(argv):
    seco = "--seco" in argv
    key = llave()
    if not key:
        print("[indexnow] Falta el archivo de la llave en la raíz de la web.")
        return 0
    st = cargar()
    if st.get("fecha") == hoy() and "--forzar" not in argv:
        print("[indexnow] Hoy ya se avisó a Bing.")
        return 0
    lote = preparar(st, urls_del_mapa())
    if not lote:
        print("[indexnow] No hay direcciones en el mapa del sitio.")
        return 0
    cuerpo = {"host": HOST, "key": key, "keyLocation": f"{SITE}/{key}.txt", "urlList": lote}
    if seco:
        print(f"[indexnow] (en seco) se avisaría a Bing de {len(lote)} páginas con la llave {key}.")
        return 0
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(cuerpo).encode(),
                                 method="POST", headers={"Content-Type": "application/json; charset=utf-8",
                                                         "User-Agent": "daz-performance-bot"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            codigo = r.status
    except urllib.error.HTTPError as e:
        codigo = e.code
    except Exception as e:  # sin red: no rompe la mejora diaria
        print(f"[indexnow] No se pudo avisar a Bing: {str(e)[:120]}")
        return 0
    print(f"[indexnow] Bing avisado de {len(lote)} páginas (respuesta {codigo}).")
    if codigo in (200, 202):
        st["fecha"] = hoy()
        st["enviadas"] = sorted(set(st.get("enviadas", [])) | set(lote))[-5000:]
        os.makedirs(os.path.dirname(ESTADO), exist_ok=True)
        json.dump(st, open(ESTADO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
