(function () {
  const STORE_DPF = "https://dazpremiumfit.com";
  const STORE_DAZMOND = "https://dazmond.com";
  const STORE_VALMONT = "https://valmontco.com";

  const I18N = {
    es: {
      nav_planner: "Planificador Total",
      nav_training: "Entrenamiento Élite",
      nav_nutrition: "Nutrición & Báscula",
      nav_supps: "Suplementación",
      nav_blog: "Ciencia & Blog",
      nav_profile: "Mi Cuenta & Telegram",
      nav_shop: "⭐ Coaching desde 1,99 €",
      eco_title: "ECOSISTEMA OFICIAL • COMMUNITY16 GROUP",
      eco_dpf: "DAZ PREMIUM FIT (Ropa Deportiva & Suplementación) ↗",
      eco_daz: "DAZMOND® (Moda & Calzado) ↗",
      eco_val: "VALMONT & CO. (Academia Financiera) ↗",
      univ_kicker: "PORTAFOLIO OFICIAL • MARCAS REGISTRADAS EN EE. UU.",
      univ_title: "Universo DAZ & Valmont"
    },
    en: {
      nav_planner: "Total Planner",
      nav_training: "Elite Training",
      nav_nutrition: "Nutrition & Scale",
      nav_supps: "Supplements",
      nav_blog: "Science & Blog",
      nav_profile: "My Account & Telegram",
      nav_shop: "⭐ Coaching from €1.99",
      eco_title: "OFFICIAL ECOSYSTEM • COMMUNITY16 GROUP",
      eco_dpf: "DAZ PREMIUM FIT (Bodybuilding Apparel & Supplements) ↗",
      eco_daz: "DAZMOND® (Fashion & Footwear) ↗",
      eco_val: "VALMONT & CO. (Financial Academy) ↗",
      univ_kicker: "OFFICIAL PORTFOLIO • U.S. REGISTERED TRADEMARKS",
      univ_title: "DAZ & Valmont Universe"
    }
  };

  // Idioma: el que la página ya decidió (data-lang), si no el guardado, si no el de la página.
  let currentLang = (function () {
    let l = document.documentElement.getAttribute("data-lang");
    if (l !== "en" && l !== "es") {
      try { l = localStorage.getItem("daz_lang"); } catch (x) { l = null; }
    }
    if (l !== "en" && l !== "es") l = (document.documentElement.lang || "es").slice(0, 2);
    return l === "en" ? "en" : "es";
  })();

  const sharedStyles = `
    :root {
      --bg-main: #060709;
      --bg-panel: #0b0d12;
      --bg-card: #101319;
      --bg-card-alt: #151922;
      --border: #222733;
      --border-gold: rgba(212, 175, 55, 0.38);
      --gold: #d4af37;
      --gold-light: #f3d266;
      --gold-soft: rgba(212, 175, 55, 0.12);
      --crimson: #991b1b;
      --crimson-bright: #ef4444;
      --text-main: #f3f4f6;
      --text-muted: #9ca3af;
      --green: #10b981;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background-color: var(--bg-main);
      color: var(--text-main);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      line-height: 1.6;
      width: 100%;
      overflow-x: hidden;
    }
    .daz-eco-bar {
      width: 100%;
      background: linear-gradient(90deg, #07080a 0%, #191409 50%, #07080a 100%);
      border-bottom: 1px solid var(--border-gold);
      padding: 7px 2.5%;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 0.75rem;
      letter-spacing: 0.8px;
      flex-wrap: wrap;
      gap: 10px;
    }
    .daz-eco-bar .eco-title { color: var(--gold); font-weight: 800; text-transform: uppercase; }
    .daz-eco-links { display: flex; gap: 20px; flex-wrap: wrap; }
    .daz-eco-links a { color: #e5e7eb; text-decoration: none; font-weight: 600; transition: color 0.2s; }
    .daz-eco-links a:hover { color: var(--gold-light); }

    .daz-header {
      position: sticky;
      top: 0;
      z-index: 999;
      width: 100%;
      background: rgba(6, 7, 9, 0.96);
      backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
      padding: 13px 2.5%;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    .daz-brand {
      display: flex;
      align-items: center;
      gap: 10px;
      text-decoration: none;
      color: #fff;
      font-weight: 900;
      font-size: 1.12rem;
      letter-spacing: 1.6px;
      text-transform: uppercase;
    }
    .daz-brand { display: inline-flex; align-items: center; gap: 10px; }
    .daz-brand-logo { width: 38px; height: 38px; border-radius: 8px; object-fit: cover; }
    .daz-brand span.gold { color: var(--gold); }
    .daz-brand span.badge-perf {
      background: var(--crimson);
      color: #fff;
      font-size: 0.68rem;
      padding: 2px 8px;
      border-radius: 3px;
      letter-spacing: 1.8px;
    }
    .daz-nav { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
    .daz-nav a.nav-link {
      color: var(--text-muted);
      text-decoration: none;
      font-size: 0.84rem;
      font-weight: 700;
      padding: 7px 12px;
      border-radius: 6px;
      border: 1px solid transparent;
      transition: all 0.2s;
    }
    .daz-nav a.nav-link:hover, .daz-nav a.nav-link.active {
      color: var(--gold);
      background: var(--gold-soft);
      border-color: var(--border-gold);
    }
    .lang-switch {
      background: #11141c;
      border: 1px solid var(--border-gold);
      color: var(--gold-light);
      padding: 6px 10px;
      border-radius: 6px;
      font-weight: 800;
      font-size: 0.78rem;
      cursor: pointer;
    }
    .daz-nav a.nav-cta {
      background: linear-gradient(135deg, var(--gold-light), var(--gold), #a67c1e);
      color: #060709;
      font-weight: 900;
      font-size: 0.8rem;
      padding: 8px 15px;
      border-radius: 6px;
      text-decoration: none;
      letter-spacing: 0.7px;
      text-transform: uppercase;
    }
    .daz-container { width: 100%; padding: 36px 2.5% 60px; }
    .t-side .t-block a.btn-primary, .t-side .t-block a.btn-outline { border-bottom: 0; text-align: center; padding: 12px 14px; }
    .t-side .t-block a.btn-primary { color: #0b0b0b !important; }
    .daz-page-banner {
      width: 100%;
      padding: 40px 2.5%;
      background:
        radial-gradient(circle at 85% 20%, rgba(212, 175, 55, 0.14), transparent 45%),
        radial-gradient(circle at 15% 85%, rgba(153, 27, 27, 0.16), transparent 45%),
        linear-gradient(180deg, #0c0e14 0%, #060709 100%);
      border-bottom: 1px solid var(--border);
    }
    .daz-page-banner .kicker {
      display: inline-block;
      font-size: 0.73rem;
      font-weight: 800;
      letter-spacing: 1.8px;
      color: var(--gold);
      border: 1px solid var(--border-gold);
      padding: 4px 12px;
      border-radius: 4px;
      margin-bottom: 12px;
      text-transform: uppercase;
    }
    .daz-page-banner h1 {
      font-size: clamp(1.85rem, 3.2vw, 2.85rem);
      font-weight: 900;
      text-transform: uppercase;
      line-height: 1.1;
      margin-bottom: 10px;
    }
    .daz-page-banner p { color: var(--text-muted); font-size: 1.02rem; max-width: 850px; }

    .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 22px; }
    .grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 22px; }
    .grid-4 { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 18px; }

    .card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 24px;
      transition: border-color 0.2s;
    }
    .card:hover { border-color: var(--border-gold); }
    .card h3 { font-size: 1.18rem; margin-bottom: 8px; color: #fff; }
    .tag {
      display: inline-block;
      font-size: 0.72rem;
      font-weight: 800;
      padding: 3px 9px;
      border-radius: 4px;
      background: var(--gold-soft);
      color: var(--gold);
      margin-bottom: 10px;
      text-transform: uppercase;
      letter-spacing: 0.6px;
    }
    .tag-red { background: rgba(185, 28, 28, 0.22); color: #fca5a5; }
    .tag-green { background: rgba(16, 185, 129, 0.18); color: #6ee7b7; }
    .btn-primary {
      background: linear-gradient(135deg, var(--gold-light), var(--gold));
      color: #060709;
      padding: 13px 24px;
      border-radius: 6px;
      font-weight: 900;
      text-decoration: none;
      border: none;
      cursor: pointer;
      font-size: 0.88rem;
      letter-spacing: 0.6px;
      text-transform: uppercase;
      display: inline-block;
    }
    .btn-outline {
      display: inline-block;
      padding: 10px 16px;
      border-radius: 6px;
      border: 1px solid var(--border-gold);
      background: rgba(212, 175, 55, 0.08);
      color: var(--gold-light);
      text-decoration: none;
      font-weight: 800;
      font-size: 0.8rem;
      letter-spacing: 0.9px;
      text-transform: uppercase;
      transition: all 0.2s;
    }
    .btn-outline:hover { background: var(--gold); color: #060709; }
    ul.clean-list { list-style: none; margin-top: 10px; }
    ul.clean-list li {
      padding: 9px 0;
      border-bottom: 1px solid #1b1f27;
      font-size: 0.92rem;
      color: #d1d5db;
    }
    ul.clean-list li:last-child { border-bottom: none; }

    /* PUBLICIDAD EDITORIAL CON FOTOGRAFÍA DE LUJO */
    .daz-luxury-showcase {
      width: 100%;
      padding: 50px 2.5%;
      background: linear-gradient(180deg, #060709 0%, #0e1017 50%, #060709 100%);
      border-top: 1px solid var(--border-gold);
      border-bottom: 1px solid var(--border);
    }
    .daz-luxury-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      margin-bottom: 26px;
      flex-wrap: wrap;
      gap: 12px;
    }
    .daz-luxury-head span { color: var(--gold); font-size: 0.78rem; font-weight: 800; letter-spacing: 1.6px; }
    .daz-luxury-head h2 { font-size: 1.55rem; font-weight: 900; text-transform: uppercase; }
    .daz-ad-card {
      position: relative;
      background: linear-gradient(145deg, #13161f, #090a0e);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: transform 0.25s, border-color 0.25s;
    }
    .daz-ad-card:hover { border-color: var(--gold); transform: translateY(-4px); }
    .daz-ad-img-wrap {
      position: relative;
      width: 100%;
      height: 220px;
      overflow: hidden;
      border-bottom: 1px solid var(--border-gold);
    }
    .daz-ad-img-wrap img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      filter: contrast(1.08) brightness(0.85);
      transition: transform 0.4s ease;
    }
    .daz-ad-card:hover .daz-ad-img-wrap img { transform: scale(1.05); }
    .daz-ad-img-overlay {
      position: absolute;
      inset: 0;
      background: linear-gradient(180deg, transparent 35%, rgba(9, 10, 14, 0.95) 100%);
    }
    .daz-ad-body {
      padding: 22px 24px 26px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      flex: 1;
    }
    .daz-ad-body small { color: var(--gold); font-size: 0.72rem; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; margin-bottom: 6px; display: block; }
    .daz-ad-body h3 { font-size: 1.32rem; font-weight: 900; margin-bottom: 10px; }
    .daz-ad-body p { color: var(--text-muted); font-size: 0.9rem; margin-bottom: 20px; }

    .daz-footer {
      width: 100%;
      padding: 28px 2.5%;
      text-align: center;
      color: var(--text-muted);
      font-size: 0.84rem;
      background: #040507;
    }
    @media (max-width: 860px) {
      .grid-2, .grid-3, .grid-4 { grid-template-columns: 1fr; }
      .daz-nav { flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch; scrollbar-width: none; width: 100%; padding-bottom: 4px; }
      .daz-nav::-webkit-scrollbar { display: none; }
      .daz-nav a.nav-link, .daz-nav .lang-switch, .daz-nav a.nav-cta { white-space: nowrap; flex: 0 0 auto; }
    }
  `;

  const styleEl = document.createElement("style");
  styleEl.textContent = sharedStyles;
  document.head.appendChild(styleEl);

  const path = window.location.pathname.split("/").pop() || "index.html";
  const t = I18N[currentLang];

  const pages = [
    { href: "index.html", label: t.nav_planner },
    { href: "rutina.html", label: currentLang === "en" ? "🏋️ Build your routine" : "🏋️ Crea tu rutina" },
{ href: "ejercicios.html", label: currentLang === "en" ? "Exercises" : "Ejercicios" },
{ href: "guia.html", label: currentLang === "en" ? "📚 Guide" : "📚 Guía" },
{ href: "entrenamiento.html", label: t.nav_training },
    { href: "nutricion.html", label: t.nav_nutrition },
    { href: "suplementacion.html", label: t.nav_supps },
    { href: "ciencia.html", label: t.nav_blog },
    { href: "perfil.html", label: t.nav_profile },
    { href: "calculadoras.html", label: currentLang === "en" ? "Calculators" : "Calculadoras" },
{ href: "faq.html", label: currentLang === "en" ? "FAQ" : "Preguntas" },
{ href: "biblioteca.html", label: currentLang === "en" ? "Library" : "Biblioteca" },
{ href: "premium.html", label: "⭐ Premium" }
  ];

  const topHTML = `
    <header class="daz-header">
      <a href="index.html" class="daz-brand"><img class="daz-brand-logo" src="assets/logo-192.png" alt="DAZ Performance" width="38" height="38" />
        <span>DAZ <span class="gold">PERFORMANCE</span></span>
      </a>
      <nav class="daz-nav">
        ${pages.map(p => `<a href="${p.href}" class="nav-link ${path === p.href ? 'active' : ''}">${p.label}</a>`).join("")}
        <button class="lang-switch" onclick="toggleDazLang()">${currentLang === "es" ? "🇺🇸 EN (USA)" : "🇪🇸 ES"}</button>
        <a href="index.html#planes" class="nav-cta">${t.nav_shop}</a>
      </nav>
    </header>
  `;

  const bottomHTML = `

    <footer class="daz-footer">
      <p><strong>DAZ PERFORMANCE</strong> • ${currentLang === "en" ? "Online fitness coaching" : "Asesoría deportiva online"} • Community16 LLC • <a href="legal.html#aviso" style="color:var(--gold); text-decoration:none;">${currentLang === "en" ? "Legal" : "Aviso legal"}</a> • <a href="legal.html#privacidad" style="color:var(--gold); text-decoration:none;">${currentLang === "en" ? "Privacy" : "Privacidad"}</a> • <a href="legal.html#terminos" style="color:var(--gold); text-decoration:none;">${currentLang === "en" ? "Terms" : "Términos"}</a></p>
      <p style="margin-top:8px">${currentLang === "en" ? "Information for guidance only; it does not replace medical advice. Talk to your doctor before starting an exercise program, diet or supplement." : "Información orientativa; no sustituye el consejo médico. Consulta a tu médico antes de empezar un programa de ejercicio, una dieta o un suplemento."}</p>
    </footer>
  `;

  document.body.insertAdjacentHTML("afterbegin", topHTML);
  // Visitante en inglés en una página que solo existe en español (biblioteca, blog, fichas de ejercicios):
  // se lo decimos claro y le dejamos a mano las guías en inglés y la prueba gratis, para que no se vaya.
  try {
    const de = document.documentElement;
    const soloEs = (de.lang || "").slice(0, 2) === "es" && !de.getAttribute("data-lang")
      && !document.querySelector('link[rel="alternate"][hreflang="en"]') && !document.querySelector('[data-l="en"]');
    let quiereEn = currentLang === "en";
    if (!quiereEn) { let g = null; try { g = localStorage.getItem("daz_lang"); } catch (x) {} quiereEn = !g && /^en/i.test(navigator.language || ""); }
    if (quiereEn && soloEs) {
      const hdr = document.querySelector(".daz-header");
      const box = '<div class="daz-es-only" lang="en" style="max-width:1100px;margin:14px auto 0;padding:12px 16px;border:1px solid var(--border-gold);border-radius:12px;background:var(--gold-soft);color:var(--text-main);font-size:.92rem;line-height:1.5">'
        + '🇪🇸 This page is only available in Spanish for now. '
        + '<a href="guia.html" style="color:var(--gold-light);font-weight:600">Read our guides in English →</a> · '
        + '<a href="start.html" style="color:var(--gold-light);font-weight:600">🎁 Start your 7-day free trial</a></div>';
      if (hdr) hdr.insertAdjacentHTML("afterend", box);
    }
  } catch (x) {}
  const addFoot = function () { if (!document.querySelector(".daz-legal, .site-foot, footer.f, footer.daz-footer")) document.body.insertAdjacentHTML("beforeend", bottomHTML); };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", addFoot); else addFoot();

  window.toggleDazLang = function () {
    const next = currentLang === "es" ? "en" : "es";
    try { localStorage.setItem("daz_lang", next); } catch (x) {}
    // Si la página tiene su versión en el otro idioma (hreflang), ir a ella.
    const alt = document.querySelector('link[rel="alternate"][hreflang="' + next + '"]');
    if (alt && alt.href && alt.href.split("#")[0] !== location.href.split("#")[0]) {
      try { location.href = new URL(alt.getAttribute("href"), location.href).pathname.split("/").pop() || "index.html"; return; } catch (x) {}
    }
    location.reload();
  };
if (path === "index.html") { const s = document.createElement("script"); s.src = "novedades.js"; document.body.appendChild(s); }
})();
