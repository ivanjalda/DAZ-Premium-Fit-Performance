"""Revisión automática de cada publicación de redes de DAZ Performance (antes de enseñarla y publicarla).

Comprueba, sin gastar nada (solo Python estándar):
- La imagen existe, se abre y es la que crea social_daily.py (que siempre lleva el logo DAZ Performance).
- El texto va en español y en inglés.
- Los enlaces solo llevan a dazperformance.com o a redes aprobadas.
- No nombra ninguna otra marca del dueño (cada negocio va por separado).
- No repite una publicación de los últimos 14 días.
- Cabe en los límites de Instagram y Facebook.
- No promete curas ni resultados garantizados.

revisar(post, posts) devuelve la lista de motivos (en español sencillo). Lista vacía = todo bien.
"""
import datetime
import os
import re
import unicodedata
import urllib.request

SITE = "https://dazperformance.com"
IMG_PREFIX = f"{SITE}/social/img/"  # imágenes hechas por social_daily.py: siempre llevan el logo
UA = {"User-Agent": "Mozilla/5.0 (DAZ Social Bot)"}

# Webs a las que se puede enlazar desde una publicación de DAZ Performance
DOMINIOS_OK = ("dazperformance.com", "t.me", "telegram.me", "instagram.com", "facebook.com", "fb.com",
               "tiktok.com", "youtube.com", "youtu.be", "pinterest.com", "threads.net")

# Otras marcas del dueño: nunca deben aparecer en DAZ Performance
OTRAS_MARCAS = {
    "DAZMOND": r"dazmond",
    "tienda DAZ Premium Fit": r"daz\s*premium\s*fit|dazpremiumfit",
    "Valmont": r"valmont",
    "Nexus": r"\bnexus\b",
    "Equity Intrinsic": r"equity\s*intrinsic",
    "Promozia": r"promozia",
    "NichoPro": r"nicho\s*pro",
    "LinguaTurbo": r"lingua\s*turbo",
    "VisaGlobo": r"visa\s*globo",
    "Aurora Alma": r"aurora\s*alma",
    "SingVoz": r"sing\s*voz",
    "SportEVLab": r"sport\s*ev\s*lab",
    "RealTribu": r"real\s*tribu",
    "LotoPulse": r"loto\s*pulse",
    "Study Analytic": r"study\s*analytic",
}

# Promesas que no se pueden hacer (salud y resultados)
PROMESAS = [
    (r"\bcur(a|an|ar|ara|aras|acion|e|es|ed|ing)\b", "promete curar algo"),
    (r"\b(sana|sanar|trata|tratar|previene|prevenir|elimina|eliminar|revierte)\s+(la |el |tu |los |las )?"
     r"(diabetes|cancer|hipertension|depresion|ansiedad|enfermedad\w*|artritis|colesterol)", "habla de tratar una enfermedad"),
    (r"\b(treat|treats|prevent|prevents|reverse|reverses|heal|heals)\s+(your |the )?"
     r"(diabetes|cancer|hypertension|depression|anxiety|disease\w*|arthritis|cholesterol)", "habla de tratar una enfermedad"),
    (r"garantiz|garantia|guarantee", "promete resultados garantizados"),
    (r"\b100\s*%\s*(seguro|efectivo|resultados|garantizado|safe|effective|results)", "promete resultados seguros al 100 %"),
    (r"\bmilagro|\bmiracle", "promete milagros"),
    (r"sin efectos secundarios|no side effects", "dice que no tiene efectos secundarios"),
    (r"\b(pierde|perder|baja|bajar|adelgaza|lose|drop)\s+\d+\s*(kg|kilos|lb|libras|pounds)\s+(en|in)\s+\d+\s*(dias|semanas|days|weeks)",
     "promete perder kilos en un plazo fijo"),
]

ES_PALABRAS = {"de", "la", "el", "tu", "para", "con", "por", "que", "los", "las", "del", "al", "mas", "cada", "dias", "mes", "y"}
EN_PALABRAS = {"the", "your", "and", "with", "you", "for", "from", "free", "every", "day", "days", "to", "of", "more", "month"}

LIMITE_INSTAGRAM = 2200
LIMITE_HASHTAGS = 30
LIMITE_FACEBOOK = 63206


def _plano(t):
    t = unicodedata.normalize("NFD", (t or "").lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def caption_instagram(p):
    """Texto que se pone en Instagram (el enlace no se puede pulsar allí, se manda a la bio)."""
    return p.get("caption", "").replace(" · https://dazperformance.com/premium.html", "\n👉 Enlace en la bio: dazperformance.com")


def _cuerpo(caption):
    """Texto sin enlaces ni hashtags, para comparar publicaciones."""
    t = re.sub(r"https?://\S+|#\w+", " ", _plano(caption))
    return re.sub(r"\W+", " ", t).strip()


def _dominios(texto):
    hosts = re.findall(r"https?://([^/\s?#]+)", texto, flags=re.I)
    sueltos = re.findall(r"(?<![\w@./-])((?:[a-z0-9-]+\.)+(?:com|net|org|es|io|co|me|app|shop|store|info|us|eu))\b", texto, flags=re.I)
    return {h.lower().split(":")[0] for h in hosts + sueltos}


def _dominio_ok(host):
    host = host[4:] if host.startswith("www.") else host
    return any(host == d or host.endswith("." + d) for d in DOMINIOS_OK)


def _jpeg_ok(path):
    """La imagen se abre: es un JPEG completo con tamaño razonable (lectura básica, sin librerías)."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return False
    if len(data) < 10_000 or data[:2] != b"\xff\xd8":
        return False
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h = int.from_bytes(data[i + 5:i + 7], "big")
            w = int.from_bytes(data[i + 7:i + 9], "big")
            return w >= 600 and h >= 600
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    return False


def _imagen_en_web(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
            return r.status == 200 and r.headers.get("Content-Type", "").startswith("image/")
    except Exception:
        return False


def revisar(p, posts, raiz=".", comprobar_web=True, ahora=None):
    motivos = []
    fecha = p.get("date", "")
    caption = p.get("caption", "") or ""
    texto = " ".join([p.get("title", ""), caption, p.get("link", "")])

    # 1. Imagen con la marca
    img = p.get("image", "") or ""
    if not img.startswith(IMG_PREFIX):
        motivos.append("la imagen no es la oficial de DAZ Performance (con el logo)")
    else:
        local = os.path.join(raiz, img[len(SITE) + 1:])
        if os.path.exists(local):
            if not _jpeg_ok(local):
                motivos.append("la imagen está dañada o no se abre")
        elif comprobar_web and not _imagen_en_web(img):
            motivos.append("la imagen no se abre")

    # 2. Español e inglés
    palabras = set(re.findall(r"[a-z]+", _plano(re.sub(r"https?://\S+|#\w+", " ", caption))))
    if len(palabras & ES_PALABRAS) < 2:
        motivos.append("falta el texto en español")
    if len(palabras & EN_PALABRAS) < 2:
        motivos.append("falta el texto en inglés")

    # 3. Enlaces permitidos
    malos = sorted(h for h in _dominios(texto) if not _dominio_ok(h))
    if malos:
        motivos.append("lleva un enlace a una web no aprobada: " + ", ".join(malos[:3]))

    # 4. Ninguna otra marca del dueño
    plano = _plano(texto)
    marcas = [nombre for nombre, rx in OTRAS_MARCAS.items() if re.search(rx, plano)]
    if marcas:
        motivos.append("nombra otra marca: " + ", ".join(marcas))

    # 5. Sin repetir en 14 días
    try:
        dia = datetime.date.fromisoformat(fecha)
    except ValueError:
        dia = (ahora or datetime.datetime.now(datetime.timezone.utc)).date()
    cuerpo, titulo = _cuerpo(caption), _plano(p.get("title", "")).strip()
    for o in posts:
        try:
            od = datetime.date.fromisoformat(o.get("date", ""))
        except ValueError:
            continue
        if od == dia or not (0 < (dia - od).days <= 14):
            continue
        if (titulo and _plano(o.get("title", "")).strip() == titulo) or (cuerpo and _cuerpo(o.get("caption", "")) == cuerpo):
            motivos.append(f"repite la publicación del {od.isoformat()}")
            break

    # 6. Límites de las redes
    ig = caption_instagram(p)
    if not caption.strip():
        motivos.append("no tiene texto")
    if len(ig) > LIMITE_INSTAGRAM:
        motivos.append(f"el texto es demasiado largo para Instagram ({len(ig)} de {LIMITE_INSTAGRAM} letras)")
    if len(re.findall(r"#\w+", ig)) > LIMITE_HASHTAGS:
        motivos.append(f"tiene más de {LIMITE_HASHTAGS} hashtags")
    if len(caption) > LIMITE_FACEBOOK:
        motivos.append("el texto es demasiado largo para Facebook")

    # 7. Sin promesas de salud ni resultados garantizados
    for rx, motivo in PROMESAS:
        if re.search(rx, plano) and motivo not in motivos:
            motivos.append(motivo)
    return motivos
