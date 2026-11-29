"""Motor de mejora diaria de DAZ Performance.

Cada día, sin que nadie toque nada:
1. Publica un artículo nuevo con base científica en el blog, con su propia página para Google.
2. Corrige contenidos del blog que contradigan la ciencia (p. ej. dosis de creatina).
3. Hace mejoras de calidad en todas las páginas (textos alternativos de imágenes, idioma,
   enlaces rotos, logo y datos para Google) y actualiza el mapa del sitio.
4. Los lunes manda al dueño un informe de crecimiento por Telegram (suscriptores y packs).
"""
import datetime
import glob
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from articulos import ARTICULOS  # noqa: E402

SITE = "https://dazperformance.com"
TOKEN = os.environ.get("TELEGRAM_TOKEN", "").strip()
OWNER_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
WORKER = os.environ.get("CF_WORKER_URL", "https://daz-performance-bot.community16jalda.workers.dev").strip().rstrip("/")
ADMIN = os.environ.get("ADMIN_SECRET", "").strip()
UA = {"User-Agent": "Mozilla/5.0 (DAZ Mejora Bot)"}
HISTORY = "data/blog_history.json"
BLOG = "data/blog_posts.json"
BOT = "https://t.me/DPFPerformance_bot"

hechos: list[str] = []

# Contenidos que contradicen la evidencia y se retiran del blog automáticamente
RETIRAR_IDS = {"creatina-dosis-real"}
RETIRAR_TEXTOS = ["0.1g/kg", "0,1 g/kg", "8 y 9 gramos diarios de creatina"]


def hoy() -> datetime.date:
    return datetime.datetime.now(datetime.timezone.utc).date()


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default


def save(path, data) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- artículos
def article_page(a: dict) -> str:
    t = html.escape(a["title"])
    s = html.escape(a["summary"])
    pts = "".join(f"<li>{html.escape(p)}</li>" for p in a["points"])
    ld = {
        "@context": "https://schema.org", "@type": "Article", "headline": a["title"],
        "description": a["summary"], "datePublished": a["iso"], "dateModified": a["iso"],
        "inLanguage": "es", "image": f"{SITE}/assets/og-image.jpg",
        "author": {"@type": "Organization", "name": "DAZ Performance"},
        "publisher": {"@type": "Organization", "name": "DAZ Performance",
                      "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/logo-512.png"}},
        "mainEntityOfPage": f"{SITE}/blog-{a['id']}.html",
    }
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{t} | DAZ Performance</title>
<meta name="description" content="{s}" />
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
.daz-article{{width:100%;max-width:none;padding:32px clamp(16px,4vw,64px) 56px;box-sizing:border-box}}
.daz-article .grid{{display:grid;grid-template-columns:minmax(0,2fr) minmax(260px,1fr);gap:28px}}
@media(max-width:900px){{.daz-article .grid{{grid-template-columns:1fr}}}}
.daz-article ul{{line-height:1.9;padding-left:20px}}
.daz-article .cta a{{display:inline-block;margin:6px 8px 0 0;padding:12px 18px;border-radius:10px;font-weight:700;text-decoration:none}}
.daz-article .cta a.p{{background:#d4111e;color:#fff}} .daz-article .cta a.s{{border:1px solid #c9a227;color:#c9a227}}
</style>
</head>
<body>
<section class="daz-page-banner">
<span class="kicker">{html.escape(a['category'])} • {a['date']} • {a['read_time']}</span>
<h1>{t}</h1>
<p>{s}</p>
</section>
<main class="daz-article">
<div class="grid">
<article class="card">
<h2 style="margin-top:0">Lo que dice la ciencia</h2>
<ul>{pts}</ul>
<h3>Consejo práctico</h3>
<p>{html.escape(a['tip'])}</p>
<p style="color:var(--text-muted,#999);font-size:.9rem">Contenido divulgativo. Si tienes una condición médica, consulta con un profesional sanitario.</p>
</article>
<aside class="card cta">
<h3 style="margin-top:0">Hazlo con un plan</h3>
<p>Sesión de entrenamiento, menú en gramos y revisión semanal personalizada en Telegram. 7 días gratis.</p>
<a class="p" href="{BOT}" target="_blank" rel="noopener">Empezar gratis</a>
<a class="s" href="premium.html">Ver packs desde 1,99 €/mes</a>
<p style="margin-top:18px"><a class="s" href="ciencia.html">← Más artículos</a></p>
</aside>
</div>
</main>
<script src="nav.js"></script>
<script src="self-heal.js"></script>
</body>
</html>
"""


def publish_article() -> None:
    history = load(HISTORY, [])
    today = hoy()
    if any(h.get("iso") == today.isoformat() for h in history):
        return
    published = {h["id"] for h in history}
    pending = [x for x in ARTICULOS if x[0] not in published]
    pick = pending[0] if pending else ARTICULOS[today.toordinal() % len(ARTICULOS)]
    aid, cat, title, summary, points, tip = pick
    words = len(" ".join([summary, tip] + points).split())
    a = {"id": aid, "category": cat, "title": title, "summary": summary, "points": points, "tip": tip,
         "date": today.strftime("%d/%m/%Y"), "iso": today.isoformat(),
         "read_time": f"{max(2, round(words / 180))} min", "page": f"blog-{aid}.html"}
    with open(a["page"], "w", encoding="utf-8") as f:
        f.write(article_page(a))
    history = [h for h in history if h["id"] != aid]
    history.insert(0, a)
    save(HISTORY, history[:400])
    hechos.append(f"Artículo nuevo publicado: {title}")


def merge_blog() -> None:
    """Une los artículos del motor con los nuevos y retira los que contradicen la evidencia."""
    data = load(BLOG, {"posts": []})
    engine_posts = [p for p in data.get("posts", []) if not p.get("page")]
    clean = []
    for p in engine_posts:
        txt = " ".join(str(v) for v in p.values())
        if p.get("id") in RETIRAR_IDS or any(r in txt for r in RETIRAR_TEXTOS):
            continue
        clean.append(p)
    hist = load(HISTORY, [])[:30]
    nuevos = [{
        "id": h["id"], "category": h["category"], "date": h["date"], "read_time": h["read_time"],
        "title": h["title"], "summary": h["summary"], "content": " ".join(h["points"][:2]), "page": h["page"],
    } for h in hist]
    ids = {n["id"] for n in nuevos}
    merged = nuevos + [p for p in clean if p.get("id") not in ids]
    new = {"updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "posts": merged}
    if [p.get("id") for p in data.get("posts", [])] != [p.get("id") for p in merged]:
        save(BLOG, new)
        hechos.append("Blog actualizado y revisado")


def patch_ciencia() -> None:
    path = "ciencia.html"
    if not os.path.exists(path):
        return
    c = open(path, encoding="utf-8").read()
    old = '<h3 style="font-size:1.3rem; margin-bottom:10px;">${p.title}</h3>'
    new = ('<h3 style="font-size:1.3rem; margin-bottom:10px;">${p.page ? `<a href="${p.page}" '
           'style="color:inherit;text-decoration:none">${p.title} →</a>` : p.title}</h3>')
    if old in c:
        c = c.replace(old, new)
        open(path, "w", encoding="utf-8").write(c)
        hechos.append("Blog: cada artículo enlaza a su página completa")


# ---------------------------------------------------------------- calidad web
def quality_pass() -> None:
    pages = sorted(p for p in glob.glob("*.html") if not p.startswith("google"))
    existing = set(pages)
    fixed = 0
    for page in pages:
        c0 = c = open(page, encoding="utf-8", errors="ignore").read()
        # Idioma de la página
        c = re.sub(r"<html(?![^>]*\blang=)", '<html lang="es"', c, count=1, flags=re.I)
        # Imágenes sin texto alternativo
        c = re.sub(r"<img(?![^>]*\balt=)([^>]*)>", r'<img alt="DAZ Performance"\1>', c, flags=re.I)
        # Enlaces internos a páginas que no existen -> inicio
        def fix_link(m):
            href = m.group(2)
            if href in existing or "/" in href or href.startswith(("http", "#", "mailto", "tel", "javascript")):
                return m.group(0)
            return f'{m.group(1)}index.html{m.group(3)}'
        c = re.sub(r'(href=")([A-Za-z0-9_\-]+\.html)(")', fix_link, c)
        # Viewport para móvil
        if "<head" in c.lower() and 'name="viewport"' not in c.lower():
            c = re.sub(r"(<head[^>]*>)", r'\1\n<meta name="viewport" content="width=device-width, initial-scale=1.0" />',
                       c, count=1, flags=re.I)
        if c != c0:
            open(page, "w", encoding="utf-8").write(c)
            fixed += 1
    if fixed:
        hechos.append(f"Calidad mejorada en {fixed} página(s): imágenes, idioma, enlaces y móvil")


def patch_nav() -> None:
    """Añade al menú las páginas nuevas (calculadoras y preguntas frecuentes)."""
    path = "nav.js"
    if not os.path.exists(path):
        return
    js = open(path, encoding="utf-8").read()
    anchor = '{ href: "premium.html", label: "⭐ Premium" }'
    if "calculadoras.html" not in js and anchor in js and os.path.exists("calculadoras.html"):
        js = js.replace(anchor, '{ href: "calculadoras.html", label: currentLang === "en" ? "Calculators" : "Calculadoras" },\n'
                        '{ href: "faq.html", label: currentLang === "en" ? "FAQ" : "Preguntas" },\n' + anchor, 1)
        open(path, "w", encoding="utf-8").write(js)
        hechos.append("Menú ampliado: Calculadoras y Preguntas frecuentes")


def brand_and_sitemap() -> None:
    try:
        import brand_assets
        pages = brand_assets.patch_pages()
        brand_assets.write_sitemap(pages)
    except Exception as e:  # el motor nunca debe romperse por esto
        print("[MEJORA] Marca/mapa no aplicado:", e)


# ---------------------------------------------------------------- informe
def tg(text: str) -> None:
    if not (TOKEN and OWNER_CHAT):
        print(text)
        return
    data = urllib.parse.urlencode({"chat_id": OWNER_CHAT, "text": text[:3900]}).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                                                      data=data, headers=UA), timeout=20)
    except Exception as e:
        print("[MEJORA] Aviso no enviado:", e)


def weekly_report() -> str:
    if hoy().weekday() != 0 or not ADMIN:
        return ""
    try:
        req = urllib.request.Request(f"{WORKER}/subscribers", headers={**UA, "Authorization": f"Bearer {ADMIN}"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read().decode())
    except Exception as e:
        return f"\n📊 Informe semanal: no disponible ({e.__class__.__name__})"
    subs = data if isinstance(data, list) else data.get("subscribers") or data.get("users") or []
    packs = {}
    for s in subs:
        for p in (s.get("packs") or []):
            packs[p] = packs.get(p, 0) + 1
    detalle = " · ".join(f"{k}: {v}" for k, v in sorted(packs.items())) or "sin packs todavía"
    return f"\n📊 Informe semanal\n👥 Clientes activos: {len(subs)}\n📦 {detalle}"


if __name__ == "__main__":
    publish_article()
    merge_blog()
    patch_ciencia()
    quality_pass()
    patch_nav()
    brand_and_sitemap()
    rep = weekly_report()
    lines = ["🚀 Mejora diaria DAZ Performance"] + [f"✅ {h}" for h in hechos]
    if rep:
        lines.append(rep)
    if hechos or rep:
        tg("\n".join(lines))
    print("\n".join(lines))
