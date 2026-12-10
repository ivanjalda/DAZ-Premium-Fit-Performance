/* DAZ Performance · Franja "Novedades de hoy" en la portada (la actualiza el motor de mejora cada día) */
(function () {
  fetch("data/novedades.json?" + new Date().toISOString().slice(0, 10)).then(r => r.json()).then(d => {
    if (!d.items || !d.items.length) return;
    const css = document.createElement("style");
    css.textContent = ".daz-nov{width:100%;padding:16px 2.5%;background:linear-gradient(90deg,#140d05,#0b0d12 60%);border-bottom:1px solid rgba(212,175,55,.38);display:flex;gap:14px;flex-wrap:wrap;align-items:center}" +
      ".daz-nov b{color:#d4af37;letter-spacing:1.4px;font-size:.78rem;text-transform:uppercase;margin-right:6px}" +
      ".daz-nov a{flex:1 1 260px;display:flex;gap:10px;align-items:center;text-decoration:none;color:#f3f4f6;background:#101319;border:1px solid #222733;border-radius:10px;padding:10px 14px;font-weight:700;font-size:.92rem}" +
      ".daz-nov a:hover{border-color:#d4af37}.daz-nov a span{color:#d4af37;font-size:.72rem;font-weight:800;text-transform:uppercase;letter-spacing:.8px}";
    document.head.appendChild(css);
    const bar = document.createElement("section");
    bar.className = "daz-nov";
    // Bilingue: el cliente de EE. UU. veia «Novedades de hoy» y titulos en espanol que llevan a paginas solo en espanol.
    // En ingles se muestran solo los contenidos que existen en ingles (la guia del dia) y la prueba gratis.
    const EN = { "Guía": "Guide", "Artículo": "Article", "Ejercicio": "Exercise", "Receta": "Recipe" };
    const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    bar.innerHTML = '<b><span data-l="es">Novedades de hoy · ' + esc(d.fecha) + '</span><span data-l="en">Today on DAZ Performance</span></b>' +
      d.items.map(i => {
        const es = '<a data-l="es" href="' + esc(i.u) + '"><span>' + esc(i.t) + "</span>" + esc(i.n) + " →</a>";
        return i.n_en ? es + '<a data-l="en" href="' + esc(i.u) + '"><span>' + (EN[i.t] || "Guide") + "</span>" + esc(i.n_en) + " →</a>" : es;
      }).join("") +
      '<a data-l="en" href="start.html"><span>Free trial</span>Start your 7-day free trial · no card needed →</a>';
    const trust = document.querySelector(".trust");
    const header = document.querySelector(".daz-header");
    if (trust && trust.nextSibling) trust.parentNode.insertBefore(bar, trust.nextSibling);
    else if (header && header.nextSibling) header.parentNode.insertBefore(bar, header.nextSibling);
    else document.body.prepend(bar);
  }).catch(() => {});
})();
