"""Descarga (una sola vez) las imágenes de demostración de los ejercicios del generador de rutinas.

Fuente: Free Exercise DB (dominio público). Se guardan en assets/ejercicios/ reducidas para que la web cargue rápido.
"""
import io
import os
import re
import urllib.request

from PIL import Image

SRC = "https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/{id}/{n}.jpg"
OUT = "assets/ejercicios"


def main():
    html = open("rutina.html", encoding="utf-8").read()
    ids = sorted(set(re.findall(r'"([A-Za-z0-9_\-]+)","[CI]"', html)))
    os.makedirs(OUT, exist_ok=True)
    new = 0
    for i in ids:
        for n in (0, 1):
            dst = f"{OUT}/{i}-{n}.jpg"
            if os.path.exists(dst):
                continue
            try:
                data = urllib.request.urlopen(urllib.request.Request(SRC.format(id=i, n=n),
                                              headers={"User-Agent": "DAZ"}), timeout=30).read()
                im = Image.open(io.BytesIO(data)).convert("RGB")
                im.thumbnail((480, 480))
                im.save(dst, quality=82, optimize=True)
                new += 1
            except Exception as e:
                print("[IMG] No disponible:", i, n, e)
    print(f"[IMG] {len(ids)} ejercicios, {new} imágenes nuevas")


if __name__ == "__main__":
    main()
