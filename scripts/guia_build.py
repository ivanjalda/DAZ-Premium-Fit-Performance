#!/usr/bin/env python3
"""Guía DAZ: convierte el temario del entrenador (data/guia/*.json) en páginas web
bilingües (español / inglés).

Genera:
  - guia.html               portada de la guía con categorías y buscador
  - guia-<id>.html          una página por tema (ES + EN en la misma página)
  - data/guia_index.json    índice para el resto de motores (novedades, redes, bot)
  - data/tecnica_daz.json   técnica DAZ por ejercicio (id de la enciclopedia)
  - bloque "Aprende con la Guía DAZ" en entrenamiento, nutrición y suplementación
"""
import glob
import html
import json
import os
import re
import unicodedata
from datetime import date

SITE = "https://dazperformance.com"

CATS = {
    "entrenamiento": ("🏋️", "Entrenamiento", "Training"),
    "cardio": ("🫁", "Cardio y resistencia", "Cardio & endurance"),
    "core": ("🧱", "Core y abdomen", "Core & abs"),
    "anatomia": ("🫀", "Anatomía y fisiología", "Anatomy & physiology"),
    "valoracion": ("📏", "Valoración y progreso", "Assessment & progress"),
    "recuperacion": ("😴", "Recuperación", "Recovery"),
    "poblaciones": ("👥", "Casos especiales", "Special populations"),
    "nutricion": ("🥗", "Nutrición", "Nutrition"),
    "dietas": ("🍽️", "Dietas y menús", "Diets & meal plans"),
    "hidratacion": ("💧", "Hidratación", "Hydration"),
    "deportes": ("⚽", "Nutrición por deporte", "Nutrition by sport"),
    "mujer": ("♀️", "Mujer y deporte", "Women & sport"),
    "suplementacion": ("💊", "Suplementación", "Supplements"),
    "mentalidad": ("🧠", "Mentalidad y hábitos", "Mindset & habits"),
}
GROUPS = [
    ("entrenar", "Entrenar", "Train", ["entrenamiento", "cardio", "core", "anatomia", "valoracion", "recuperacion", "poblaciones"]),
    ("comer", "Comer", "Eat", ["nutricion", "dietas", "hidratacion", "deportes", "mujer"]),
    ("suplementar", "Suplementar", "Supplement", ["suplementacion"]),
    ("mente", "Mente", "Mind", ["mentalidad"]),
]
PAGE_CATS = {
    "entrenamiento.html": GROUPS[0][3] + ["mentalidad"],
    "nutricion.html": GROUPS[1][3],
    "suplementacion.html": GROUPS[2][3],
}
MARK_S, MARK_E = "<!-- DAZ-GUIA:START -->", "<!-- DAZ-GUIA:END -->"


def e(s) -> str:
    return html.escape(str(s or ""), quote=True)


def slug(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:70] or "tema"


def bi(es: str, en: str, tag: str = "span") -> str:
    return f'<{tag} data-l="es">{e(es)}</{tag}><{tag} data-l="en">{e(en or es)}</{tag}>'


def cell(c) -> tuple[str, str]:
    c = str(c)
    if " / " in c:
        a, b = c.split(" / ", 1)
        return a.strip(), b.strip()
    return c, c


LANG_HEAD = """<script>(function(){var l='es';try{var q=new URLSearchParams(location.search).get('lang');l=(q==='en'||q==='es')?q:(localStorage.getItem('daz_lang')||((navigator.language||'').toLowerCase().indexOf('es')===0?'es':'en'));l=l==='en'?'en':'es';localStorage.setItem('daz_lang',l)}catch(x){}document.documentElement.setAttribute('data-lang',l);document.documentElement.lang=l;})();</script>
<style>
html[data-lang="en"] [data-l="es"],html:not([data-lang="en"]) [data-l="en"]{display:none!important}
.g-wrap{width:100%;padding:30px 2.5% 60px}
.g-cats{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:8px 0 22px}
.g-cats button{background:var(--bg-card,#101319);border:1px solid var(--border,#222733);border-radius:12px;padding:16px;color:#fff;font-weight:900;font-size:1rem;cursor:pointer;text-align:left}
.g-cats button small{display:block;color:var(--gold,#d4af37);font-size:.78rem;margin-top:4px}
.g-cats button.on{border-color:var(--gold,#d4af37);background:rgba(212,175,55,.12)}
.g-groups{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:14px}
.g-groups button{background:#0b0d12;border:1px solid var(--border,#222733);color:#fff;border-radius:999px;padding:10px 18px;font-weight:800;cursor:pointer}
.g-groups button.on{background:linear-gradient(135deg,#ef4444,#991b1b);border-color:#d4af37}
.g-search{width:100%;padding:14px;border-radius:10px;background:#0b0d12;border:1px solid var(--border,#222733);color:#fff;font-size:1rem;margin-bottom:18px}
.g-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.g-card{display:flex;flex-direction:column;background:var(--bg-card,#101319);border:1px solid var(--border,#222733);border-radius:14px;padding:20px;text-decoration:none;color:#fff;transition:border-color .2s,transform .2s}
.g-card:hover{border-color:var(--gold,#d4af37);transform:translateY(-2px)}
.g-card .k{color:var(--gold,#d4af37);font-size:.75rem;font-weight:900;letter-spacing:.6px;text-transform:uppercase}
.g-card h3{margin:8px 0;font-size:1.12rem;line-height:1.3}
.g-card p{color:#9ca3af;font-size:.93rem;line-height:1.5;flex:1}
.g-card .go{color:#f3d266;font-weight:800;margin-top:10px}
.t-layout{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:24px;align-items:start}
@media(max-width:980px){.t-layout{grid-template-columns:minmax(0,1fr)}}
.t-layout>*{min-width:0}
.t-block{background:var(--bg-card,#101319);border:1px solid var(--border,#222733);border-radius:14px;padding:22px;margin-bottom:16px}
.t-block h2{font-size:1.25rem;margin:0 0 10px;color:#fff}
.t-block p{color:#d1d5db;line-height:1.75;font-size:1.02rem}
.t-keys{list-style:none;padding:0;margin:0}
.t-keys li{padding:10px 0 10px 30px;position:relative;color:#e5e7eb;line-height:1.55;border-bottom:1px solid rgba(255,255,255,.05)}
.t-keys li:before{content:"✔";position:absolute;left:4px;color:#10b981;font-weight:900}
.t-table{width:100%;border-collapse:collapse;font-size:.95rem}
.t-table th{background:rgba(212,175,55,.14);color:#f3d266;text-align:left;padding:10px;border:1px solid var(--border,#222733)}
.t-table td{padding:10px;border:1px solid var(--border,#222733);color:#e5e7eb}
.t-tablewrap{overflow-x:auto}
.t-tip{background:linear-gradient(135deg,rgba(239,68,68,.16),rgba(212,175,55,.12));border:1px solid #d4af37;border-radius:14px;padding:20px;margin-bottom:16px}
.t-tip b{color:#f3d266}
.t-side{position:sticky;top:90px}
.t-side .t-block a{display:block;color:#e5e7eb;text-decoration:none;padding:9px 0;border-bottom:1px solid rgba(255,255,255,.06);font-weight:600}
.t-side .t-block a:hover{color:#f3d266}
.t-side .t-block a.btn-primary,.t-side .t-block a.btn-outline{border-bottom:0;text-align:center;padding:12px 14px}
.t-side .t-block a.btn-primary{color:#0b0b0b}
.t-cta{display:flex;flex-direction:column;gap:10px}
.t-crumbs{color:#9ca3af;font-size:.85rem;margin-bottom:14px}
.t-crumbs a{color:#f3d266;text-decoration:none}
.t-note{color:#6b7280;font-size:.8rem;margin-top:10px}
</style>"""


def head(title: str, desc: str, canonical: str, ld: dict | None = None) -> str:
    ldj = f'\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}" />
<link rel="alternate" hreflang="es" href="{canonical}" />
<link rel="alternate" hreflang="en" href="{canonical}" />
{LANG_HEAD}{ldj}
</head>
<body>
"""


PIE_LEGAL = '<footer class="daz-footer daz-legal">\n<p><strong>DAZ PERFORMANCE</strong> • <span data-l="es">Asesoría deportiva online</span><span data-l="en">Online fitness coaching</span> • Community16 LLC • <a href="legal.html#aviso" style="color:var(--gold,#d4af37);text-decoration:none"><span data-l="es">Aviso legal</span><span data-l="en">Legal notice</span></a> • <a href="legal.html#privacidad" style="color:var(--gold,#d4af37);text-decoration:none"><span data-l="es">Privacidad</span><span data-l="en">Privacy</span></a> • <a href="legal.html#terminos" style="color:var(--gold,#d4af37);text-decoration:none"><span data-l="es">Términos y cancelación</span><span data-l="en">Terms &amp; cancellation</span></a> • <a href="legal.html#cookies" style="color:var(--gold,#d4af37);text-decoration:none"><span data-l="es">Cookies</span><span data-l="en">Cookies</span></a> • <a href="https://www.instagram.com/dazperformance.oficial/" target="_blank" rel="noopener me" style="color:var(--gold,#d4af37);text-decoration:none">Instagram @dazperformance.oficial</a></p>\n<p style="margin-top:8px;max-width:900px;margin-left:auto;margin-right:auto"><span data-l="es">La información de DAZ Performance es orientativa y no sustituye el consejo médico. Consulta a tu médico antes de empezar un programa de ejercicio, una dieta o un suplemento, sobre todo si tienes alguna enfermedad, lesión o estás embarazada.</span><span data-l="en">DAZ Performance information is for guidance only and does not replace medical advice. Talk to your doctor before starting an exercise program, diet or supplement, especially if you have a medical condition, an injury or are pregnant.</span></p>\n</footer>\n'

FOOT = """<script src="nav.js"></script>
<script src="self-heal.js"></script>
<script>document.addEventListener('click',function(ev){var b=ev.target.closest('.lang-switch');if(b){setTimeout(function(){var l='es';try{l=localStorage.getItem('daz_lang')||'es'}catch(x){}document.documentElement.setAttribute('data-lang',l);},50);}});</script>
</body>
</html>
""".replace("</body>", PIE_LEGAL + "</body>", 1)


def load_topics() -> list[dict]:
    topics, seen = [], set()
    for f in sorted(glob.glob("data/guia/*.json")):
        if os.path.basename(f) == "tecnica.json":
            continue
        try:
            data = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        for t in data if isinstance(data, list) else []:
            if not isinstance(t, dict) or not t.get("titulo_es"):
                continue
            t["id"] = slug(t.get("id") or t["titulo_es"])
            if t["id"] in seen:
                t["id"] = t["id"] + "-2"
            seen.add(t["id"])
            if t.get("seccion") not in CATS:
                t["seccion"] = "entrenamiento"
            topics.append(t)
    return topics


def table_html(tb: dict) -> str:
    if not tb or not tb.get("filas"):
        return ""
    ces, cen = tb.get("cols_es") or [], tb.get("cols_en") or tb.get("cols_es") or []
    th = "".join(f"<th>{bi(a, b)}</th>" for a, b in zip(ces, cen + ces[len(cen):]))
    rows = ""
    for r in tb["filas"]:
        rows += "<tr>" + "".join(f"<td>{bi(*cell(c))}</td>" for c in r) + "</tr>"
    return (f'<div class="t-block"><h2>{bi(tb.get("titulo_es", "Tabla"), tb.get("titulo_en", "Table"))}</h2>'
            f'<div class="t-tablewrap"><table class="t-table"><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div></div>')


def topic_page(t: dict, related: list[dict]) -> str:
    ic, ces, cen = CATS[t["seccion"]]
    url = f"{SITE}/guia-{t['id']}.html"
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": t["titulo_es"],
          "description": t.get("resumen_es", ""), "inLanguage": ["es", "en"],
          "author": {"@type": "Organization", "name": "DAZ Performance"},
          "publisher": {"@type": "Organization", "name": "DAZ Performance", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/logo-192.png"}},
          "mainEntityOfPage": url, "dateModified": date.today().isoformat()}
    out = head(f"{t['titulo_es']} | Guía DAZ Performance", t.get("resumen_es", "")[:155], url, ld)
    out += (f'<section class="daz-page-banner"><span class="kicker">{ic} {bi("GUÍA DAZ · " + ces.upper(), "DAZ GUIDE · " + cen.upper())}</span>'
            f'<h1>{bi(t["titulo_es"], t.get("titulo_en"))}</h1><p>{bi(t.get("resumen_es"), t.get("resumen_en"))}</p></section>\n')
    out += '<main class="g-wrap">'
    out += (f'<div class="t-crumbs"><a href="index.html">{bi("Inicio", "Home")}</a> › <a href="guia.html">{bi("Guía DAZ", "DAZ Guide")}</a> › '
            f'<a href="guia.html#{t["seccion"]}">{bi(ces, cen)}</a></div>')
    out += '<div class="t-layout"><div>'
    for b in t.get("bloques") or []:
        out += f'<div class="t-block"><h2>{bi(b.get("h_es"), b.get("h_en"))}</h2><p>{bi(b.get("p_es"), b.get("p_en"))}</p></div>'
    out += table_html(t.get("tabla"))
    kes, ken = t.get("claves_es") or [], t.get("claves_en") or []
    if kes:
        lis_es = "".join(f"<li>{e(k)}</li>" for k in kes)
        lis_en = "".join(f"<li>{e(k)}</li>" for k in (ken or kes))
        out += (f'<div class="t-block"><h2>{bi("Claves para aplicarlo", "Key takeaways")}</h2>'
                f'<ul class="t-keys" data-l="es">{lis_es}</ul><ul class="t-keys" data-l="en">{lis_en}</ul></div>')
    if t.get("consejo_es"):
        out += f'<div class="t-tip"><b>{bi("Consejo del coach DAZ:", "DAZ coach tip:")}</b> {bi(t["consejo_es"], t.get("consejo_en"))}</div>'
    out += (f'<p class="t-note">{bi("Contenido elaborado por el equipo DAZ Performance a partir de formación certificada en entrenamiento personal, nutrición deportiva, suplementación y coaching. Es información educativa: ante cualquier problema de salud, consulta con un profesional sanitario.", "Content created by the DAZ Performance team from certified training in personal training, sports nutrition, supplementation and coaching. It is educational information: for any health issue, talk to a healthcare professional.")}</p>')
    out += '</div><aside class="t-side">'
    out += ('<div class="t-block t-cta">'
            f'<h2>{bi("Llévalo a la práctica", "Put it into practice")}</h2>'
            f'<a class="btn-primary" href="rutina.html">{bi("Crear mi rutina", "Build my routine")}</a>'
            f'<a class="btn-outline" href="calculadoras.html">{bi("Calcular mis calorías y macros", "Calculate my calories & macros")}</a>'
            f'<a class="btn-outline" href="premium.html">{bi("Plan diario en Telegram", "Daily plan on Telegram")}</a></div>')
    if related:
        out += f'<div class="t-block"><h2>{bi("Sigue aprendiendo", "Keep learning")}</h2>'
        for r in related:
            out += f'<a href="guia-{r["id"]}.html">{bi(r["titulo_es"], r.get("titulo_en"))}</a>'
        out += "</div>"
    out += "</aside></div></main>\n" + FOOT
    return out


def hub_page(topics: list[dict]) -> str:
    counts = {k: sum(1 for t in topics if t["seccion"] == k) for k in CATS}
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Guía DAZ Performance",
          "url": f"{SITE}/guia.html", "hasPart": [{"@type": "Article", "headline": t["titulo_es"], "url": f"{SITE}/guia-{t['id']}.html"} for t in topics]}
    out = head("Guía DAZ: entrenamiento, nutrición, suplementación y mentalidad | DAZ Performance",
               f"{len(topics)} guías prácticas de entrenamiento, hipertrofia, cardio, nutrición deportiva, dietas, suplementos y mentalidad, en español e inglés.",
               f"{SITE}/guia.html", ld)
    out += (f'<section class="daz-page-banner"><span class="kicker">{bi("GUÍA DAZ · CIENCIA APLICADA AL GIMNASIO", "DAZ GUIDE · SCIENCE APPLIED TO THE GYM")}</span>'
            f'<h1>{bi("Todo lo que necesitas saber para entrenar, comer y progresar", "Everything you need to train, eat and progress")}</h1>'
            f'<p>{bi(f"{len(topics)} guías creadas por entrenadores certificados en entrenamiento personal, nutrición deportiva, suplementación y coaching. Explicado fácil y listo para aplicar.", f"{len(topics)} guides by coaches certified in personal training, sports nutrition, supplementation and coaching. Easy to read and ready to apply.")}</p></section>\n')
    out += '<main class="g-wrap">'
    out += '<div class="g-groups" id="grp"><button class="on" data-g="">' + bi("Todo", "All") + "</button>"
    for gk, ges, gen, _ in GROUPS:
        out += f'<button data-g="{gk}">{bi(ges, gen)}</button>'
    out += "</div>"
    out += '<div class="g-cats" id="cats">'
    for k, (ic, ces, cen) in CATS.items():
        if counts[k]:
            grp = next(g[0] for g in GROUPS if k in g[3])
            out += f'<button data-c="{k}" data-grp="{grp}">{ic} {bi(ces, cen)}<small>{counts[k]} {bi("guías", "guides")}</small></button>'
    out += "</div>"
    out += ('<input class="g-search" id="q" placeholder="Buscar: creatina, déficit calórico, hipertrofia, cardio en ayunas… / Search: creatine, calorie deficit, hypertrophy…">'
            '<div class="g-grid" id="grid">')
    for t in topics:
        ic, ces, cen = CATS[t["seccion"]]
        txt = slug(" ".join([t["titulo_es"], t.get("titulo_en", ""), t.get("resumen_es", ""), t.get("resumen_en", "")])).replace("-", " ")
        out += (f'<a class="g-card" href="guia-{t["id"]}.html" data-c="{t["seccion"]}" data-t="{e(txt)}">'
                f'<span class="k">{ic} {bi(ces, cen)}</span><h3>{bi(t["titulo_es"], t.get("titulo_en"))}</h3>'
                f'<p>{bi(t.get("resumen_es"), t.get("resumen_en"))}</p><span class="go">{bi("Leer guía →", "Read guide →")}</span></a>')
    out += "</div>"
    out += (f'<section class="card" style="margin-top:26px;display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between">'
            f'<div><h3>{bi("¿Quieres que lo apliquemos por ti?", "Want us to apply it for you?")}</h3>'
            f'<p style="color:var(--text-muted)">{bi("Crea tu rutina con 3–4 ejercicios por músculo o recibe cada mañana tu entrenamiento y tu dieta en Telegram.", "Build your routine with 3–4 exercises per muscle or get your daily workout and diet on Telegram every morning.")}</p></div>'
            f'<div style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn-primary" href="rutina.html">{bi("Crear mi rutina", "Build my routine")}</a>'
            f'<a class="btn-outline" href="premium.html">{bi("Ver packs", "See packs")}</a></div></section>')
    out += """</main>
<script>
(function(){
 var grp='',cat='';
 function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/[^a-z0-9]+/g,' ');}
 var G={};document.querySelectorAll('#cats button').forEach(function(b){G[b.dataset.c]=b.dataset.grp;});
 function draw(){
  var q=norm(document.getElementById('q').value).trim();
  document.querySelectorAll('#cats button').forEach(function(b){b.style.display=(!grp||b.dataset.grp===grp)?'':'none';b.classList.toggle('on',b.dataset.c===cat);});
  document.querySelectorAll('#grid .g-card').forEach(function(c){
   var ok=(!cat||c.dataset.c===cat)&&(!grp||G[c.dataset.c]===grp)&&(!q||q.split(' ').every(function(w){return c.dataset.t.indexOf(w)>=0;}));
   c.style.display=ok?'':'none';});
 }
 document.getElementById('grp').addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;grp=b.dataset.g;cat='';
  document.querySelectorAll('#grp button').forEach(function(x){x.classList.toggle('on',x===b);});draw();});
 document.getElementById('cats').addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;cat=(cat===b.dataset.c)?'':b.dataset.c;location.hash=cat;draw();});
 document.getElementById('q').addEventListener('input',draw);
 var h=location.hash.slice(1);if(h&&G[h]){cat=h;}
 draw();
})();
</script>
""" + FOOT
    return out


def section_block(topics: list[dict], cats: list[str]) -> str:
    sel = [t for t in topics if t["seccion"] in cats]
    if not sel:
        return ""
    cards = ""
    for t in sel[:12]:
        ic, ces, cen = CATS[t["seccion"]]
        cards += (f'<a class="g-card" href="guia-{t["id"]}.html"><span class="k">{ic} {bi(ces, cen)}</span>'
                  f'<h3>{bi(t["titulo_es"], t.get("titulo_en"))}</h3><p>{bi(t.get("resumen_es"), t.get("resumen_en"))}</p></a>')
    return (f'{MARK_S}\n<section style="width:100%;padding:30px 2.5%;border-top:1px solid rgba(212,175,55,.3)">'
            '<style>html[data-lang="en"] [data-l="es"],html:not([data-lang="en"]) [data-l="en"]{display:none!important}'
            '.g-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}'
            '.g-card{display:flex;flex-direction:column;background:var(--bg-card,#101319);border:1px solid var(--border,#222733);border-radius:14px;padding:18px;text-decoration:none;color:#fff}'
            '.g-card:hover{border-color:var(--gold,#d4af37)}.g-card .k{color:var(--gold,#d4af37);font-size:.72rem;font-weight:900;text-transform:uppercase}'
            '.g-card h3{margin:8px 0;font-size:1.05rem}.g-card p{color:#9ca3af;font-size:.9rem;line-height:1.5}</style>'
            '<script>(function(){var l=document.documentElement.getAttribute("data-lang");if(l!=="en"&&l!=="es"){l="es";try{l=localStorage.getItem("daz_lang")||"es"}catch(x){}}document.documentElement.setAttribute("data-lang",l);})();</script>'
            f'<span class="kicker" style="color:#f3d266;font-weight:900;letter-spacing:1px;font-size:.8rem">{bi("GUÍA DAZ", "DAZ GUIDE")}</span>'
            f'<h2 style="margin:6px 0 6px">{bi("Aprende con la Guía DAZ", "Learn with the DAZ Guide")}</h2>'
            f'<p style="color:#9ca3af;margin-bottom:16px">{bi(f"{len(sel)} guías prácticas de esta sección, creadas por entrenadores certificados.", f"{len(sel)} practical guides for this section, by certified coaches.")}</p>'
            f'<div class="g-grid">{cards}</div>'
            f'<p style="margin-top:16px"><a class="btn-primary" href="guia.html">{bi("Ver toda la guía", "See the full guide")}</a></p></section>\n{MARK_E}\n')


def patch_sections(topics: list[dict]) -> None:
    for page, cats in PAGE_CATS.items():
        if not os.path.exists(page):
            continue
        c = open(page, encoding="utf-8").read()
        c = re.sub(re.escape(MARK_S) + r".*?" + re.escape(MARK_E) + r"\n?", "", c, flags=re.S)
        blk = section_block(topics, cats)
        anchor = '<script src="nav.js"'
        if blk and anchor in c:
            c = c.replace(anchor, blk + anchor, 1)
        elif blk and "</body>" in c:
            c = c.replace("</body>", blk + "</body>", 1)
        open(page, "w", encoding="utf-8").write(c)


def tecnica() -> None:
    """Asocia la técnica del temario con los ejercicios de la enciclopedia."""
    src = "data/guia/tecnica.json"
    if not (os.path.exists(src) and os.path.exists("data/ejercicios.json")):
        return
    try:
        tec = json.load(open(src, encoding="utf-8"))
        ej = json.load(open("data/ejercicios.json", encoding="utf-8"))
    except Exception:
        return
    items = ej if isinstance(ej, list) else ej.get("items", [])

    def words(s):
        return set(w for w in slug(s).split("-") if len(w) > 2 and w not in {"the", "with", "and"})

    out = {}
    for t in tec:
        tw = words(t.get("nombre_en", "")) | words(t.get("nombre_es", ""))
        best, score = None, 0.0
        for x in items:
            xw = words(x.get("en", "")) | words(x.get("n", ""))
            if not xw:
                continue
            inter = len(tw & xw)
            s = inter / (len(tw | xw) or 1)
            if s > score:
                best, score = x, s
        if best and score >= 0.45 and best["id"] not in out:
            out[best["id"]] = {k: t.get(k) for k in ("nombre_es", "nombre_en", "pasos_es", "pasos_en", "errores_es", "errores_en", "respiracion_es", "respiracion_en")}
    json.dump(out, open("data/tecnica_daz.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("Técnica DAZ asociada a", len(out), "ejercicios")


def main() -> None:
    topics = load_topics()
    if not topics:
        print("Sin temas en data/guia")
        return
    order = list(CATS)
    topics.sort(key=lambda t: (order.index(t["seccion"]), t["titulo_es"]))
    for f in glob.glob("guia-*.html"):
        os.remove(f)
    for t in topics:
        rel = [r for r in topics if r["seccion"] == t["seccion"] and r["id"] != t["id"]][:8]
        open(f"guia-{t['id']}.html", "w", encoding="utf-8").write(topic_page(t, rel))
    open("guia.html", "w", encoding="utf-8").write(hub_page(topics))
    idx = [{"id": t["id"], "s": t["seccion"], "es": t["titulo_es"], "en": t.get("titulo_en", ""),
            "r_es": t.get("resumen_es", ""), "r_en": t.get("resumen_en", ""),
            "k_es": (t.get("claves_es") or [])[:5], "k_en": (t.get("claves_en") or [])[:5],
            "tip_es": t.get("consejo_es", ""), "tip_en": t.get("consejo_en", "")} for t in topics]
    json.dump(idx, open("data/guia_index.json", "w", encoding="utf-8"), ensure_ascii=False)
    patch_sections(topics)
    tecnica()
    print("Guía DAZ:", len(topics), "temas")


if __name__ == "__main__":
    main()
