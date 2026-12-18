#!/usr/bin/env python3
"""Motor 5 · Estudio diario de la competencia (DAZ Performance).

Lee cada día las páginas públicas de 3 competidores reales de coaching online en EE. UU.
(Trainwell, Future y Caliber), saca lo que enseñan arriba (título, descripción, titular,
precios en dólares, prueba gratis, garantía, plan anual, opiniones) y lo compara con la
portada de dazperformance.com. Guarda el resultado en data/competencia.json con:
  - lo que tiene cada competidor,
  - lo que tenemos nosotros,
  - mejoras concretas que aún no tenemos (con el competidor que las hace),
  - la mejora del día (la primera de la lista, para que el motor de mejora o el turno la aplique).
No toca precios, pagos ni redes. Si una web no responde, se apunta y se sigue.
Solo librería estándar. Uso: python scripts/competencia.py [--offline carpeta_con_html]
"""
import datetime
import html
import json
import os
import re
import sys
import urllib.request

COMPETIDORES = [
    {"nombre": "Trainwell", "url": "https://www.trainwell.net/"},
    {"nombre": "Future", "url": "https://www.future.co/"},
    {"nombre": "Caliber", "url": "https://caliberstrong.com/"},
]
NUESTRA = "index.html"
SALIDA = "data/competencia.json"
UA = "Mozilla/5.0 (compatible; DAZPerformanceBot/1.0; +https://dazperformance.com/)"

# Señales de venta que se comparan. Cada una: patrón en el texto visible y la mejora que propone.
SENALES = [
    ("prueba_gratis", r"free trial|try (it )?free|prueba gratis|d[ií]as gratis|days free",
     "Prueba gratis visible arriba", "Free trial visible at the top"),
    ("garantia", r"money[- ]back|guarantee|garant[ií]a|reembolso",
     "Garantía de devolución clara junto al botón de pago (requiere tu sí: es una condición de venta)",
     "Clear money-back guarantee next to the pay button (needs owner approval)"),
    ("plan_anual", r"annual|yearly|per year|/yr|anual|al a[ñn]o",
     "Plan anual con descuento (requiere tu sí: es un precio)", "Discounted annual plan (needs owner approval)"),
    ("opiniones", r"customer reviews|\b\d[.,]\d ?(?:stars?|★)|testimonials?|\bratings\b|opiniones de clientes|valoraciones",
     "Opiniones reales de clientes (solo cuando las haya; nunca inventadas)",
     "Real customer reviews (only once they exist; never invented)"),
    ("coach_humano", r"real (human )?coach|certified (personal )?trainer|your (own )?coach|entrenador certificado|tu coach",
     "Decir arriba que hay un coach humano certificado", "Say above the fold that a certified human coach is included"),
    ("app_movil", r"app store|google play|download the app|\bios\b|\bandroid\b|en tu m[oó]vil|on your phone",
     "Explicar que funciona en el móvil sin instalar nada más que Telegram",
     "Explain it works on the phone with only Telegram"),
    ("nutricion", r"nutrition|macros|meal plan|nutrici[oó]n|dieta",
     "Nutrición incluida en el titular", "Nutrition included in the headline"),
    ("check_in", r"check[- ]?ins?|weekly|accountability|revisi[oó]n semanal",
     "Revisión semanal y acompañamiento visibles arriba", "Weekly check-ins and accountability visible at the top"),
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(2_000_000).decode("utf-8", "replace")


def texto_visible(doc):
    doc = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", doc)
    doc = re.sub(r"(?s)<[^>]+>", " ", doc)
    return re.sub(r"\s+", " ", html.unescape(doc)).strip()


def meta(doc, name):
    m = re.search(r'(?is)<meta[^>]+(?:name|property)=["\']%s["\'][^>]*content=["\']([^"\']*)' % re.escape(name), doc)
    return html.unescape(m.group(1)).strip() if m else ""


def tag(doc, t):
    m = re.search(r"(?is)<%s[^>]*>(.*?)</%s>" % (t, t), doc)
    return texto_visible(m.group(1))[:200] if m else ""


def analizar(doc):
    txt = texto_visible(doc)
    low = txt.lower()
    precios = sorted({p for p in re.findall(r"\$\s?\d{1,4}(?:\.\d{2})?", txt)}, key=lambda x: float(re.sub(r"[^\d.]", "", x) or 0))[:8]
    euros = sorted({p for p in re.findall(r"\d{1,4}(?:[.,]\d{2})?\s?€|€\s?\d{1,4}(?:[.,]\d{2})?", txt)})[:8]
    return {
        "titulo": tag(doc, "title"),
        "descripcion": meta(doc, "description") or meta(doc, "og:description"),
        "titular": tag(doc, "h1"),
        "precios": precios + euros,
        "senales": {k: bool(re.search(p, low)) for k, p, _, _ in SENALES},
        "palabras": len(txt.split()),
    }


def main():
    offline = None
    if "--offline" in sys.argv:
        offline = sys.argv[sys.argv.index("--offline") + 1]
    hoy = datetime.date.today().isoformat()
    comp = []
    for c in COMPETIDORES:
        fila = {"nombre": c["nombre"], "url": c["url"]}
        try:
            if offline:
                with open(os.path.join(offline, c["nombre"].lower() + ".html"), encoding="utf-8") as f:
                    doc = f.read()
            else:
                doc = fetch(c["url"])
            fila.update(analizar(doc))
            fila["ok"] = True
        except Exception as e:  # una web caída no para el motor
            fila["ok"] = False
            fila["error"] = str(e)[:160]
        comp.append(fila)
        print(("✅ " if fila["ok"] else "⚠️ ") + c["nombre"], fila.get("precios", ""), fila.get("error", ""))

    with open(NUESTRA, encoding="utf-8") as f:
        nuestra = analizar(f.read())

    mejoras = []
    for k, _, es, en in SENALES:
        quien = [c["nombre"] for c in comp if c.get("ok") and c["senales"].get(k)]
        if quien and not nuestra["senales"].get(k):
            mejoras.append({"senal": k, "es": es, "en": en, "lo_hacen": quien,
                            "necesita_permiso": "requiere tu s" in es or "nunca inventadas" in es})
    # primero lo que se puede aplicar sin permiso
    mejoras.sort(key=lambda m: (m["necesita_permiso"], -len(m["lo_hacen"])))
    precio_ref = [p for c in comp if c.get("ok") for p in c.get("precios", []) if p.startswith("$")]

    out = {
        "fecha": hoy,
        "competidores": comp,
        "nosotros": {"web": "https://dazperformance.com/", **nuestra},
        "precios_competencia_usd": precio_ref,
        "mejoras": mejoras,
        "mejora_del_dia": next((m for m in mejoras if not m["necesita_permiso"]), None),
        "nota": "Estudio automático de páginas públicas. Las mejoras que tocan precios, garantías u opiniones solo se aplican con el sí del dueño.",
    }
    os.makedirs("data", exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    ok = sum(1 for c in comp if c.get("ok"))
    print(f"Competencia: {ok}/{len(comp)} webs leídas · {len(mejoras)} mejoras posibles · mejora del día: "
          f"{(out['mejora_del_dia'] or {}).get('es', 'ninguna sin permiso')}")
    return 0


if __name__ == "__main__":
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    sys.exit(main())
