"""Motor SEO técnico y camino a la prueba gratis (DAZ Performance).

Cada día, después de que se generen las guías y el blog:
1. Mide todas las páginas: título (Google corta a unos 60 caracteres), descripción,
   canonical, hreflang en páginas bilingües, datos estructurados (JSON-LD), un solo H1,
   imágenes sin texto alternativo, enlaces internos rotos y botón hacia la prueba gratis.
2. Repara solo lo que es seguro y repetible:
   - acorta los títulos largos cambiando el final «| Guía DAZ Performance» o
     «| DAZ Performance» por «| DAZ»;
   - añade el botón «Empieza gratis 7 días» (start.html) en guías y artículos que no lo tengan.
3. Guarda la nota y el historial en data/seo_tecnico.json (máximo 60 días).

No envía mensajes: el resultado lo leen el director y la predicción semanal.
Uso: python scripts/seo_tecnico.py [--seco]   (--seco mide y no cambia nada)
"""
import datetime
import glob
import json
import os
import re
import sys

SECO = "--seco" in sys.argv
OUT = "data/seo_tecnico.json"
MAX_TITULO = 65
MARCA = "<!--daz-cta-prueba-->"

CTA_BI = (MARCA + '<a class="btn-primary" href="start.html">'
          '<span data-l="es">🎁 Empieza gratis 7 días</span><span data-l="en">🎁 Start your 7-day free trial</span></a>')
CTA_ES = (MARCA + '<a class="p" href="start.html">🎁 Empieza gratis 7 días · Free 7-day trial</a>')


def paginas():
    return sorted(p for p in glob.glob("*.html") if not p.startswith("google"))


def acortar_titulo(c: str):
    m = re.search(r"<title>(.*?)</title>", c, re.S)
    if not m:
        return c, False
    t = m.group(1).strip()
    if len(t) <= MAX_TITULO:
        return c, False
    for suf in (" | Guía DAZ Performance", " | DAZ Performance"):
        if t.endswith(suf):
            nuevo = t[: -len(suf)] + " | DAZ"
            return c.replace(m.group(0), f"<title>{nuevo}</title>", 1), True
    return c, False


def poner_cta(pagina: str, c: str):
    if MARCA in c or "start.html" in c:
        return c, False
    if not (pagina.startswith("guia-") or pagina.startswith("blog-")):
        return c, False
    bilingue = 'data-l="es"' in c
    # Guías: dentro del cuadro «Llévalo a la práctica», como primer botón.
    m = re.search(r'(<div class="t-block t-cta"><h2>.*?</h2>)', c, re.S)
    if m:
        return c.replace(m.group(1), m.group(1) + CTA_BI, 1), True
    # Artículos del blog: en el cuadro lateral «Hazlo con un plan».
    m = re.search(r'(<aside class="card cta">\s*<h3[^>]*>.*?</h3>)', c, re.S)
    if m:
        return c.replace(m.group(1), m.group(1) + "\n" + (CTA_BI if bilingue else CTA_ES), 1), True
    return c, False


def medir(pagina: str, c: str, existentes: set) -> list:
    f = []
    t = re.search(r"<title>(.*?)</title>", c, re.S)
    if not t:
        f.append("sin_titulo")
    elif len(t.group(1).strip()) > MAX_TITULO:
        f.append("titulo_largo")
    d = re.search(r'<meta name="description" content="([^"]*)"', c)
    if not d:
        f.append("sin_descripcion")
    elif not 50 <= len(d.group(1)) <= 165:
        f.append("descripcion_medida")
    if 'rel="canonical"' not in c:
        f.append("sin_canonical")
    if 'data-l="en"' in c and "hreflang" not in c:
        f.append("bilingue_sin_hreflang")
    if "application/ld+json" not in c:
        f.append("sin_datos_estructurados")
    if len(re.findall(r"<h1[\s>]", c, re.I)) != 1:
        f.append("h1_no_unico")
    if re.search(r"<img(?![^>]*\balt=)[^>]*>", c, re.I):
        f.append("imagen_sin_alt")
    for href in re.findall(r'href="([A-Za-z0-9_\-]+\.html)', c):
        if href not in existentes:
            f.append("enlace_roto")
            break
    if (pagina.startswith("guia-") or pagina.startswith("blog-")) and "start.html" not in c:
        f.append("sin_boton_prueba")
    return f


def nota(fallos_por_pagina: dict, total: int) -> float:
    puntos = total * 10
    perdidos = sum(len(v) for v in fallos_por_pagina.values())
    return round(max(0.0, 100.0 * (puntos - perdidos) / puntos), 1) if total else 0.0


def main():
    pags = paginas()
    existentes = set(pags)
    antes, despues, arreglos = {}, {}, {"titulos": 0, "botones": 0}
    for p in pags:
        c0 = open(p, encoding="utf-8", errors="ignore").read()
        f = medir(p, c0, existentes)
        if f:
            antes[p] = f
        c = c0
        if not SECO:
            c, ok = acortar_titulo(c)
            arreglos["titulos"] += ok
            c, ok = poner_cta(p, c)
            arreglos["botones"] += ok
            if c != c0:
                open(p, "w", encoding="utf-8").write(c)
        f2 = medir(p, c, existentes)
        if f2:
            despues[p] = f2
    resumen = {}
    for v in despues.values():
        for x in v:
            resumen[x] = resumen.get(x, 0) + 1
    hoy = datetime.date.today().isoformat()
    estado = {"fecha": hoy, "paginas": len(pags), "nota_antes": nota(antes, len(pags)),
              "nota": nota(despues, len(pags)), "arreglos": arreglos,
              "pendientes": dict(sorted(resumen.items(), key=lambda x: -x[1])),
              "ejemplos": {k: [p for p, v in despues.items() if k in v][:5] for k in resumen}}
    prev = {}
    if os.path.exists(OUT):
        try:
            prev = json.load(open(OUT, encoding="utf-8"))
        except Exception:
            prev = {}
    hist = [h for h in prev.get("historial", []) if h.get("fecha") != hoy]
    hist.append({"fecha": hoy, "nota": estado["nota"], "arreglos": arreglos})
    estado["historial"] = hist[-60:]
    print(json.dumps({k: estado[k] for k in ("paginas", "nota_antes", "nota", "arreglos", "pendientes")},
                     ensure_ascii=False))
    if not SECO:
        os.makedirs("data", exist_ok=True)
        json.dump(estado, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
