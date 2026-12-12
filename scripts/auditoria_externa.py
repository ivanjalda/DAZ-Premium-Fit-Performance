#!/usr/bin/env python3
"""Auditoría diaria de lo que DAZ Performance enseña fuera de la web (punto 25).

Revisa lo que ven Google, Bing, Pinterest, Instagram y Facebook:
  - Redes: que cada día de la última semana se haya publicado, y que ningún texto mencione otras marcas
    (DAZ Premium Fit, DAZMOND, Valmont…), precios que no existen o enlaces a páginas que no existen.
  - Pinterest (social/feed.xml): XML válido; cada pin con imagen que existe y enlace a una página real.
  - Google y Bing (sitemap.xml): cada dirección existe; las páginas de venta están dentro.
  - Fichas de Google (datos estructurados JSON-LD): se pueden leer sin errores.
Guarda data/auditoria_externa.json. Si aparece un problema NUEVO (que ayer no estaba), manda un solo
mensaje claro al Telegram del dueño. No cambia nada por su cuenta. Solo librería estándar.
"""
import datetime
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

SITE = "https://dazperformance.com"
OTRAS_MARCAS = re.compile(r"premium\s*fit|dazpremiumfit|\bdpf\b|dazmond|valmont|sportevlab|nexus terminal", re.I)
PRECIOS_OK = {"1,99", "2,99", "4,99", "1.99", "2.99", "4.99", "0", "2,98", "2.98"}  # 2,98 = ahorro del Pack Completo
VENTA = ["index.html", "start.html", "premium.html", "online-personal-trainer.html", "entrenador-personal-online.html"]
SALIDA = "data/auditoria_externa.json"


def local(url):
    """Ruta del archivo de la web que corresponde a una dirección de dazperformance.com (o None si es externa)."""
    u = urllib.parse.urlparse(url)
    if u.netloc and "dazperformance.com" not in u.netloc:
        return None
    path = urllib.parse.unquote(u.path).lstrip("/") or "index.html"
    if path.endswith("/"):
        path += "index.html"
    return path


def existe(url):
    p = local(url)
    return True if p is None else os.path.exists(p)


def auditar(hoy):
    problemas = []

    # 1. Redes: publicaciones y textos
    try:
        posts = json.load(open("social/posts.json", encoding="utf-8"))
    except (OSError, ValueError):
        posts = []
        problemas.append("No se puede leer social/posts.json")
    try:
        publicadas = json.load(open("social/published.json", encoding="utf-8"))
    except (OSError, ValueError):
        publicadas = {}
    for p in posts[-14:]:
        d, cap = p.get("date", "?"), p.get("caption", "")
        if OTRAS_MARCAS.search(cap):
            problemas.append(f"Redes {d}: el texto nombra otra marca ({OTRAS_MARCAS.search(cap).group(0)})")
        for precio in re.findall(r"(\d+[.,]\d{2})\s?€|€\s?(\d+[.,]\d{2})", cap):
            v = precio[0] or precio[1]
            if v not in PRECIOS_OK:
                problemas.append(f"Redes {d}: precio {v} € que no está en los planes")
        for url in re.findall(r"https?://[^\s)\"']+", cap) + [p.get("link", "")]:
            if url and not existe(url):
                problemas.append(f"Redes {d}: enlace a una página que no existe ({url})")
        if p.get("image") and not existe(p["image"]):
            problemas.append(f"Redes {d}: falta la imagen {p['image']}")
    faltan = []
    for i in range(1, 8):
        dia = (hoy - datetime.timedelta(days=i)).isoformat()
        if dia not in publicadas and any(x.get("date") == dia for x in posts):
            faltan.append(dia)
    if faltan:
        problemas.append("Redes: días de la última semana creados pero sin publicar: " + ", ".join(faltan))

    # 2. Pinterest (RSS)
    try:
        root = ET.parse("social/feed.xml").getroot()
        for it in root.iter("item"):
            link = (it.findtext("link") or "").strip()
            titulo = it.findtext("title") or ""
            if link and not existe(link):
                problemas.append(f"Pinterest: pin con enlace roto ({link})")
            if OTRAS_MARCAS.search(titulo + (it.findtext("description") or "")):
                problemas.append(f"Pinterest: pin que nombra otra marca ({titulo[:60]})")
            for enc in it.iter("enclosure"):
                if enc.get("url") and not existe(enc.get("url")):
                    problemas.append(f"Pinterest: falta la imagen {enc.get('url')}")
    except (OSError, ET.ParseError) as e:
        problemas.append(f"Pinterest: el RSS social/feed.xml no se puede leer ({e})")

    # 3. Google y Bing (mapa del sitio)
    try:
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [l.text.strip() for l in ET.parse("sitemap.xml").getroot().findall("s:url/s:loc", ns)]
        for loc in locs:
            if not existe(loc):
                problemas.append(f"Google/Bing: el mapa del sitio apunta a una página que no existe ({loc})")
        enmapa = {local(l) for l in locs}
        for v in VENTA:
            if os.path.exists(v) and v not in enmapa and not (v == "index.html" and "" in enmapa):
                problemas.append(f"Google/Bing: la página de venta {v} no está en el mapa del sitio")
    except (OSError, ET.ParseError) as e:
        problemas.append(f"Google/Bing: sitemap.xml no se puede leer ({e})")

    # 4. Fichas de Google (JSON-LD) y marca en páginas de venta
    for v in VENTA:
        if not os.path.exists(v):
            continue
        doc = open(v, encoding="utf-8").read()
        for bloque in re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>', doc):
            try:
                json.loads(bloque)
            except ValueError:
                problemas.append(f"Google: datos estructurados con error en {v}")
        if re.search(r"placeholder_|lorem ipsum|\bTODO:", doc, re.I):
            problemas.append(f"Web: texto de relleno en {v}")
    return sorted(set(problemas))


def telegram(texto):
    token = os.environ.get("TELEGRAM_TOKEN", "").strip()
    chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat:
        return False
    data = json.dumps({"chat_id": chat, "text": texto[:3900], "disable_web_page_preview": True}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=data,
                                 headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=20).read()
        return True
    except Exception as e:  # noqa: BLE001
        print("Telegram no disponible:", e)
        return False


def main():
    hoy = datetime.date.today()
    problemas = auditar(hoy)
    try:
        antes = set(json.load(open(SALIDA, encoding="utf-8")).get("problemas", []))
    except (OSError, ValueError):
        antes = set()
    nuevos = [p for p in problemas if p not in antes]
    os.makedirs("data", exist_ok=True)
    json.dump({"fecha": hoy.isoformat(), "problemas": problemas, "nuevos": nuevos,
               "estado": "perfecto" if not problemas else f"{len(problemas)} por revisar"},
              open(SALIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Auditoría externa: {len(problemas)} problemas ({len(nuevos)} nuevos)")
    for p in problemas:
        print(" -", p)
    if nuevos and "--sin-aviso" not in sys.argv:
        telegram("🔎 DAZ Performance · revisión de lo publicado fuera\n" + "\n".join("• " + p for p in nuevos[:15]))
    return 0


if __name__ == "__main__":
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    sys.exit(main())
