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
from biblioteca import EJERCICIOS, RECETAS  # noqa: E402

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
@media(max-width:900px){{.daz-article .grid{{grid-template-columns:minmax(0,1fr)}}}}
.daz-article .grid>*{{min-width:0}}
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
<footer class="daz-footer daz-legal">
<p><strong>DAZ PERFORMANCE</strong> • Asesoría deportiva online • Community16 LLC • <a href="legal.html#aviso" style="color:var(--gold,#d4af37);text-decoration:none">Aviso legal</a> • <a href="legal.html#privacidad" style="color:var(--gold,#d4af37);text-decoration:none">Privacidad</a> • <a href="legal.html#terminos" style="color:var(--gold,#d4af37);text-decoration:none">Términos y cancelación</a> • <a href="legal.html#cookies" style="color:var(--gold,#d4af37);text-decoration:none">Cookies</a> • <a href="https://www.instagram.com/dazperformance.oficial/" target="_blank" rel="noopener me" style="color:var(--gold,#d4af37);text-decoration:none">Instagram @dazperformance.oficial</a></p>
<p style="margin-top:8px;max-width:900px;margin-left:auto;margin-right:auto">La información de DAZ Performance es orientativa y no sustituye el consejo médico. Consulta a tu médico antes de empezar un programa de ejercicio, una dieta o un suplemento, sobre todo si tienes alguna enfermedad, lesión o estás embarazada.</p>
</footer>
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


# ---------------------------------------------------------------- ejercicios y recetas
LIB = "data/biblioteca.json"
PAGE_CSS = """<style>
.daz-article{width:100%;max-width:none;padding:32px clamp(16px,4vw,64px) 56px;box-sizing:border-box}
.daz-article .grid{display:grid;grid-template-columns:minmax(0,2fr) minmax(260px,1fr);gap:28px}
@media(max-width:900px){.daz-article .grid{grid-template-columns:minmax(0,1fr)}}
.daz-article .grid>*{min-width:0}
.daz-article ol,.daz-article ul{line-height:1.9;padding-left:22px}
.macro{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0}
.macro div{background:var(--gold-soft,#221c08);border:1px solid var(--border-gold,#6b5a1e);border-radius:8px;padding:10px;text-align:center}
.macro b{display:block;font-size:1.3rem;color:var(--gold-light,#f3d266)}
.cta a{display:inline-block;margin:6px 8px 0 0}
</style>"""


def simple_page(title, desc, kicker, main_html, ld) -> str:
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{html.escape(title)} | DAZ Performance</title>
<meta name="description" content="{html.escape(desc)}" />
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{PAGE_CSS}
</head>
<body>
<section class="daz-page-banner">
<span class="kicker">{html.escape(kicker)}</span>
<h1>{html.escape(title)}</h1>
<p>{html.escape(desc)}</p>
</section>
<main class="daz-article">
<div class="grid">
<article class="card">{main_html}</article>
<aside class="card cta">
<h3 style="margin-top:0">Tu plan, cada día</h3>
<p style="color:var(--text-muted)">Sesión de entrenamiento, menú en gramos y revisión semanal personalizada en Telegram. 7 días gratis.</p>
<a class="btn-primary" href="{BOT}" target="_blank" rel="noopener">Empezar gratis</a>
<a class="btn-outline" href="premium.html">Packs desde 1,99 €/mes</a>
<p style="margin-top:16px"><a class="btn-outline" href="biblioteca.html">← Biblioteca completa</a></p>
</aside>
</div>
</main>
<script src="nav.js"></script>
<script src="self-heal.js"></script>
<footer class="daz-footer daz-legal">
<p><strong>DAZ PERFORMANCE</strong> • Asesoría deportiva online • Community16 LLC • <a href="legal.html#aviso" style="color:var(--gold,#d4af37);text-decoration:none">Aviso legal</a> • <a href="legal.html#privacidad" style="color:var(--gold,#d4af37);text-decoration:none">Privacidad</a> • <a href="legal.html#terminos" style="color:var(--gold,#d4af37);text-decoration:none">Términos y cancelación</a> • <a href="legal.html#cookies" style="color:var(--gold,#d4af37);text-decoration:none">Cookies</a> • <a href="https://www.instagram.com/dazperformance.oficial/" target="_blank" rel="noopener me" style="color:var(--gold,#d4af37);text-decoration:none">Instagram @dazperformance.oficial</a></p>
<p style="margin-top:8px;max-width:900px;margin-left:auto;margin-right:auto">La información de DAZ Performance es orientativa y no sustituye el consejo médico. Consulta a tu médico antes de empezar un programa de ejercicio, una dieta o un suplemento, sobre todo si tienes alguna enfermedad, lesión o estás embarazada.</p>
</footer>
</body>
</html>
"""


def publish_library() -> None:
    lib = load(LIB, {"ejercicios": [], "recetas": []})
    today = hoy().isoformat()
    fecha = hoy().strftime("%d/%m/%Y")
    # Ejercicio del día
    if not any(e.get("iso") == today for e in lib["ejercicios"]):
        done_ids = {e["id"] for e in lib["ejercicios"]}
        nxt = next((e for e in EJERCICIOS if e[0] not in done_ids), None)
        if nxt:
            eid, name, musc, mat, pasos, errores, reps = nxt
            body = (f"<span class='tag'>{html.escape(musc)}</span> <span class='tag'>{html.escape(mat)}</span>"
                    f"<h2>Cómo se hace</h2><ol>{''.join(f'<li>{html.escape(x)}</li>' for x in pasos)}</ol>"
                    f"<h3>Errores que debes evitar</h3><ul>{''.join(f'<li>{html.escape(x)}</li>' for x in errores)}</ul>"
                    f"<h3>Series recomendadas</h3><p>{html.escape(reps)}</p>")
            ld = {"@context": "https://schema.org", "@type": "HowTo", "name": f"Cómo hacer {name}",
                  "step": [{"@type": "HowToStep", "text": x} for x in pasos]}
            page = f"ejercicio-{eid}.html"
            open(page, "w", encoding="utf-8").write(simple_page(
                f"{name}: técnica correcta paso a paso", f"Guía de {name.lower()} para {musc.lower()}: pasos, errores comunes y series recomendadas.",
                f"BIBLIOTECA DE EJERCICIOS • {musc.upper()}", body, ld))
            lib["ejercicios"].insert(0, {"id": eid, "name": name, "musc": musc, "page": page, "iso": today, "date": fecha})
            hechos.append(f"Ejercicio nuevo: {name}")
    # Receta del día
    if not any(r.get("iso") == today for r in lib["recetas"]):
        done_ids = {r["id"] for r in lib["recetas"]}
        nxt = next((r for r in RECETAS if r[0] not in done_ids), None)
        if nxt:
            rid, name, obj, kc, pr, hc, gr, ingr, pasos = nxt
            body = (f"<span class='tag'>{html.escape(obj)}</span>"
                    f"<div class='macro'><div><b>{kc}</b>kcal</div><div><b>{pr} g</b>proteína</div>"
                    f"<div><b>{hc} g</b>hidratos</div><div><b>{gr} g</b>grasas</div></div>"
                    f"<h2>Ingredientes (1 ración)</h2><ul>{''.join(f'<li>{html.escape(x)}</li>' for x in ingr)}</ul>"
                    f"<h3>Preparación</h3><ol>{''.join(f'<li>{html.escape(x)}</li>' for x in pasos)}</ol>"
                    "<p style='color:var(--text-muted);font-size:.9rem'>Valores aproximados por ración.</p>")
            ld = {"@context": "https://schema.org", "@type": "Recipe", "name": name, "recipeYield": "1 ración",
                  "recipeIngredient": ingr, "recipeInstructions": [{"@type": "HowToStep", "text": x} for x in pasos],
                  "nutrition": {"@type": "NutritionInformation", "calories": f"{kc} kcal", "proteinContent": f"{pr} g",
                                "carbohydrateContent": f"{hc} g", "fatContent": f"{gr} g"},
                  "author": {"@type": "Organization", "name": "DAZ Performance"}}
            page = f"receta-{rid}.html"
            open(page, "w", encoding="utf-8").write(simple_page(
                name, f"Receta fitness: {name.lower()}. {kc} kcal y {pr} g de proteína por ración. Ideal para {obj.lower()}.",
                f"RECETAS FITNESS • {obj.upper()}", body, ld))
            lib["recetas"].insert(0, {"id": rid, "name": name, "obj": obj, "kcal": kc, "prot": pr, "page": page,
                                      "iso": today, "date": fecha})
            hechos.append(f"Receta nueva: {name}")
    save(LIB, lib)
    build_biblioteca(lib)


# Caja «Prueba tu plan 7 días gratis» (el motor de páginas sin llamada a la acción marcaba biblioteca.html).
PLAN_CTA = '<!-- DAZ-PLAN-CTA:START -->\n<section id="daz-plan-cta" style="width:100%;padding:28px clamp(16px,4vw,64px);background:linear-gradient(90deg,#1a1206,#0b0d12);border-top:1px solid rgba(212,175,55,.38);display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between;box-sizing:border-box">\n<div style="min-width:0;flex:1 1 320px"><strong style="color:#f3d266;font-size:1.1rem;display:block;margin-bottom:6px" data-cta="t">🎁 PRUEBA TU PLAN 7 DÍAS GRATIS</strong>\n<p style="color:#cbd5e1;margin:0;line-height:1.55" data-cta="p">Entrenamiento, menú en gramos y suplementos cada mañana en Telegram. Sin tarjeta · Sin permanencia.</p></div>\n<div style="display:flex;gap:10px;flex-wrap:wrap">\n<a style="display:inline-flex;align-items:center;font-weight:900;padding:13px 20px;border-radius:10px;text-decoration:none;background:linear-gradient(135deg,#d4af37,#f3d266);color:#0b0b0b" href="start.html?lang=es" data-cta="a">Empezar gratis 7 días</a>\n<a style="display:inline-flex;align-items:center;font-weight:900;padding:13px 20px;border-radius:10px;text-decoration:none;border:1px solid rgba(255,255,255,.25);color:#fff" href="premium.html?lang=es" data-cta="b">Ver planes desde 1,99 €/mes</a>\n</div></section>\n<script>(function(){var l=\'es\';try{var q=new URLSearchParams(location.search).get(\'lang\');var d=document.documentElement.getAttribute(\'data-lang\');l=(q===\'en\'||q===\'es\')?q:(d===\'en\'||d===\'es\')?d:(localStorage.getItem(\'daz_lang\')||\'es\');}catch(x){}\nif(l!==\'en\')return;var T={t:\'🎁 TRY YOUR PLAN FREE FOR 7 DAYS\',p:\'Workout, meals in grams and supplements every morning on Telegram. No card · No commitment.\',a:\'Start your 7-day free trial\',b:\'See plans from €1.99/mo\'};\ndocument.querySelectorAll(\'#daz-plan-cta [data-cta]\').forEach(function(n){var k=n.getAttribute(\'data-cta\');n.textContent=T[k];if(n.tagName===\'A\')n.href=n.href.replace(\'lang=es\',\'lang=en\');});})();</script>\n<!-- DAZ-PLAN-CTA:END -->\n'


def build_biblioteca(lib) -> None:
    arts = load(HISTORY, [])
    def cards(items, sub):
        return "".join(f"<a class='card' href='{i['page']}' style='text-decoration:none;display:block'>"
                       f"<span class='tag'>{html.escape(sub(i))}</span><h3>{html.escape(i.get('name') or i.get('title'))}</h3>"
                       f"<p style='color:var(--text-muted)'>{i['date']}</p></a>" for i in items) or "<p>Muy pronto.</p>"
    body = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Biblioteca DAZ: ejercicios, recetas fitness y artículos | DAZ Performance</title>
<meta name="description" content="Biblioteca que crece cada día: técnica de ejercicios paso a paso, recetas fitness con macros y artículos con base científica." />
</head>
<body>
<section class="daz-page-banner">
<span class="kicker">BIBLIOTECA • NUEVO CONTENIDO CADA DÍA</span>
<h1>Biblioteca DAZ Performance</h1>
<p>{len(lib['ejercicios'])} ejercicios, {len(lib['recetas'])} recetas y {len(arts)} artículos con base científica. Cada día se añade contenido nuevo.</p>
</section>
<main class="daz-container">
<h2 style="margin:6px 0 14px">🏋️ Ejercicios</h2><div class="grid-4">{cards(lib['ejercicios'], lambda i: i['musc'])}</div>
<h2 style="margin:30px 0 14px">🍽️ Recetas fitness</h2><div class="grid-4">{cards(lib['recetas'], lambda i: f"{i['kcal']} kcal · {i['prot']} g proteína")}</div>
<h2 style="margin:30px 0 14px">📚 Artículos</h2><div class="grid-4">{cards(arts, lambda i: i['category'])}</div>
</main>
<script src="nav.js"></script>
<script src="self-heal.js"></script>
<footer class="daz-footer daz-legal">
<p><strong>DAZ PERFORMANCE</strong> • Asesoría deportiva online • Community16 LLC • <a href="legal.html#aviso" style="color:var(--gold,#d4af37);text-decoration:none">Aviso legal</a> • <a href="legal.html#privacidad" style="color:var(--gold,#d4af37);text-decoration:none">Privacidad</a> • <a href="legal.html#terminos" style="color:var(--gold,#d4af37);text-decoration:none">Términos y cancelación</a> • <a href="legal.html#cookies" style="color:var(--gold,#d4af37);text-decoration:none">Cookies</a> • <a href="https://www.instagram.com/dazperformance.oficial/" target="_blank" rel="noopener me" style="color:var(--gold,#d4af37);text-decoration:none">Instagram @dazperformance.oficial</a></p>
<p style="margin-top:8px;max-width:900px;margin-left:auto;margin-right:auto">La información de DAZ Performance es orientativa y no sustituye el consejo médico. Consulta a tu médico antes de empezar un programa de ejercicio, una dieta o un suplemento, sobre todo si tienes alguna enfermedad, lesión o estás embarazada.</p>
</footer>
</body>
</html>
"""
    body = body.replace('<footer class="daz-footer daz-legal">', PLAN_CTA + '<footer class="daz-footer daz-legal">', 1)
    old = open("biblioteca.html", encoding="utf-8").read() if os.path.exists("biblioteca.html") else ""
    import re as _re
    if _re.sub(r"<!-- DAZ-BRAND:START -->.*?<!-- DAZ-BRAND:END -->\n?", "", old, flags=_re.S) != body:
        open("biblioteca.html", "w", encoding="utf-8").write(body)
    # Novedades para la portada
    nov = []
    if arts:
        nov.append({"t": "Artículo", "n": arts[0]["title"], "u": arts[0]["page"]})
    if lib["ejercicios"]:
        nov.append({"t": "Ejercicio", "n": lib["ejercicios"][0]["name"], "u": lib["ejercicios"][0]["page"]})
    if lib["recetas"]:
        nov.append({"t": "Receta", "n": lib["recetas"][0]["name"], "u": lib["recetas"][0]["page"]})
    guia = load("data/guia_index.json", [])
    if guia:
        g = guia[hoy().toordinal() % len(guia)]
        nov.insert(0, {"t": "Guía", "n": g["es"], "n_en": g.get("en") or "", "u": f"guia-{g['id']}.html"})
    save("data/novedades.json", {"fecha": hoy().strftime("%d/%m/%Y"), "items": nov})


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
        hechos.append("Menú ampliado: Calculadoras y Preguntas frecuentes")
    first = '{ href: "entrenamiento.html", label: t.nav_training }'
    if "rutina.html" not in js and first in js and os.path.exists("rutina.html"):
        js = js.replace(first, '{ href: "rutina.html", label: currentLang === "en" ? "🏋️ Build your routine" : "🏋️ Crea tu rutina" },\n' + first, 1)
        hechos.append("Menú ampliado: Crea tu rutina")
    if "ejercicios.html" not in js and first in js and os.path.exists("ejercicios.html"):
        js = js.replace(first, '{ href: "ejercicios.html", label: currentLang === "en" ? "Exercises" : "Ejercicios" },\n' + first, 1)
        hechos.append("Menú ampliado: Ejercicios")
    if "guia.html" not in js and first in js and os.path.exists("guia.html"):
        js = js.replace(first, '{ href: "guia.html", label: currentLang === "en" ? "📚 Guide" : "📚 Guía" },\n' + first, 1)
        hechos.append("Menú ampliado: Guía DAZ")
    if "biblioteca.html" not in js and anchor in js and os.path.exists("biblioteca.html"):
        js = js.replace(anchor, '{ href: "biblioteca.html", label: currentLang === "en" ? "Library" : "Biblioteca" },\n' + anchor, 1)
        hechos.append("Menú ampliado: Biblioteca")
    if "novedades.js" not in js:
        js = js.replace("})();", 'if (path === "index.html") { const s = document.createElement("script"); s.src = "novedades.js"; document.body.appendChild(s); }\n})();', 1) if js.rstrip().endswith("})();") else js
    open(path, "w", encoding="utf-8").write(js)


def promo_generator() -> None:
    """Enlace destacado al generador de rutinas en la página de entrenamiento."""
    path = "entrenamiento.html"
    if not (os.path.exists(path) and os.path.exists("rutina.html")):
        return
    c = open(path, encoding="utf-8").read()
    if "daz-gen-promo" in c or "</section>" not in c:
        return
    promo = ('\n<section id="daz-gen-promo" style="width:100%;padding:22px 2.5%;background:linear-gradient(90deg,#1a1206,#0b0d12);'
             'border-bottom:1px solid rgba(212,175,55,.38);display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between">'
             '<div><strong style="color:#f3d266;font-size:1.15rem">NUEVO · Crea tu rutina a medida</strong>'
             '<p style="color:#9ca3af;margin:4px 0 0">Push/Pull/Legs frecuencia 2, Torso/Pierna, Weider, Arnold o Full Body. '
             'Elige objetivo, días y músculo a priorizar: 3–4 ejercicios por músculo con vídeo de técnica, cardio y nutrición.</p></div>'
             '<a class="btn-primary" href="rutina.html">Crear mi rutina</a></section>')
    c = c.replace("</section>", "</section>" + promo, 1)
    open(path, "w", encoding="utf-8").write(c)
    hechos.append("Entrenamiento: acceso destacado al generador de rutinas")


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
    publish_library()
    merge_blog()
    patch_ciencia()
    quality_pass()
    patch_nav()
    promo_generator()
    brand_and_sitemap()
    rep = weekly_report()
    lines = ["🚀 Mejora diaria DAZ Performance"] + [f"✅ {h}" for h in hechos]
    if rep:
        lines.append(rep)
    if hechos or rep:
        tg("\n".join(lines))
    print("\n".join(lines))
