/* DAZ Performance · Atención al cliente automática + guía personal (ES/EN) */
(function () {
  if (window.__dazSupport) return; window.__dazSupport = 1;
  var EN = (document.documentElement.lang || navigator.language || "es").toLowerCase().indexOf("en") === 0 || location.pathname.indexOf("/en") === 0;
  var BOT = "https://t.me/DPFPerformance_bot";
  var MAIL = "social@dazperformance.com";
  var T = EN ? {
    btn: "Help", title: "DAZ Support · 24/7", hi: "Hi! Ask me anything about plans, packs, payments or training.",
    ph: "Type your question…", send: "Send", guide: "My guide", faqs: "Frequent questions",
    none: "I'll pass this to a person. Write to us on Telegram or by email and you'll get an answer within 24 h:",
    tg: "Open Telegram bot", mail: "Email us"
  } : {
    btn: "Ayuda", title: "Atención DAZ · 24/7", hi: "¡Hola! Pregúntame lo que quieras sobre planes, packs, pagos o entrenamiento.",
    ph: "Escribe tu pregunta…", send: "Enviar", guide: "Mi guía", faqs: "Preguntas frecuentes",
    none: "Te paso con una persona. Escríbenos por Telegram o por correo y te respondemos en menos de 24 h:",
    tg: "Abrir el bot de Telegram", mail: "Escribir un correo"
  };
  var FAQ = [
    { k: ["precio", "cuesta", "price", "cost", "pack", "plan"], es: "Packs: Entrenamiento 2,99 €/mes · Nutrición 2,99 €/mes · Suplementos 1,99 €/mes · Completo 4,99 €/mes (todo incluido). Mira /premium.html.", en: "Packs: Training €2.99/mo · Nutrition €2.99/mo · Supplements €1.99/mo · Complete €4.99/mo (everything). See /premium.html." },
    { k: ["prueba", "gratis", "trial", "free"], es: "Tienes 7 días gratis con todo incluido al empezar en el bot de Telegram con /start. Sin tarjeta.", en: "You get 7 free days with everything when you start the Telegram bot with /start. No card needed." },
    { k: ["cancel", "baja", "anular"], es: "Puedes cancelar cuando quieras desde el enlace del recibo de Stripe que te llega por correo. Sigues teniendo acceso hasta el final del mes pagado.", en: "Cancel anytime from the Stripe receipt link in your email. You keep access until the end of the paid month." },
    { k: ["pago", "pagar", "tarjeta", "pay", "card", "stripe", "factura", "invoice"], es: "Los pagos son seguros con Stripe (tarjeta, Apple Pay, Google Pay). El recibo te llega por correo al momento.", en: "Payments are secure via Stripe (card, Apple Pay, Google Pay). Your receipt arrives by email instantly." },
    { k: ["revis", "review", "check", "progreso", "progress", "peso", "weight"], es: "Cada domingo el bot te hace la revisión semanal (/revision): peso, sueño, agua, entrenos y energía. Con eso ajusta tus calorías y tu entrenamiento de la semana siguiente.", en: "Every Sunday the bot runs your weekly review (/revision): weight, sleep, water, workouts and energy. It then adjusts your calories and training for next week." },
    { k: ["dieta", "menu", "menú", "comida", "diet", "meal", "macro", "caloria", "calorie"], es: "Con el Pack Nutrición recibes cada día tu menú en gramos (desayuno, comida, merienda y cena) ajustado a tu peso y objetivo.", en: "With the Nutrition Pack you get a daily menu in grams (4 meals) adjusted to your weight and goal." },
    { k: ["entren", "rutina", "sesion", "sesión", "train", "workout", "routine"], es: "Con el Pack Entrenamiento recibes cada mañana tu sesión del día con series, repeticiones, descansos y técnica, y la fase de la semana.", en: "With the Training Pack you get your daily session every morning: sets, reps, rest, technique and the weekly phase." },
    { k: ["suplement", "creatina", "proteina", "proteína", "supplement", "creatine", "whey"], es: "El Pack Suplementos te da tu pauta diaria (creatina, proteína, vitamina D…) con dosis según tu peso.", en: "The Supplements Pack gives you a daily protocol (creatine, protein, vitamin D…) dosed to your weight." },
    { k: ["telegram", "bot", "empezar", "start", "registr", "sign"], es: "Empieza en el bot: abre Telegram, pulsa /start y responde 4 preguntas (idioma, objetivo, peso y días). En 1 minuto tienes tu plan.", en: "Start in the bot: open Telegram, tap /start and answer 4 questions (language, goal, weight, days). Your plan is ready in 1 minute." },
    { k: ["hola", "buenas", "hello", "hi", "hey"], es: "¡Hola! ¿En qué te ayudo? Puedes preguntarme por packs, pagos, dieta o entrenamiento.", en: "Hi! How can I help? Ask about packs, payments, diet or training." },
    { k: ["gracias", "thanks", "thank"], es: "¡A ti! Aquí estoy para lo que necesites. 💪", en: "You're welcome! I'm here whenever you need. 💪" }
  ];
  var GUIDE = EN ? [
    "1. Open the Telegram bot and tap /start (7 days free).",
    "2. Answer: language, goal, weight and training days.",
    "3. Every morning at 07:00 you get your session, menu and habits.",
    "4. Sunday: weekly review with /revision — we adjust your plan.",
    "5. Choose your pack in /premium to keep going after the trial.",
    "6. Type /guia in the bot anytime to see your next step."
  ] : [
    "1. Abre el bot de Telegram y pulsa /start (7 días gratis).",
    "2. Responde: idioma, objetivo, peso y días de entreno.",
    "3. Cada mañana a las 07:00 recibes tu sesión, tu menú y tus hábitos.",
    "4. Domingo: revisión semanal con /revision y ajustamos tu plan.",
    "5. Elige tu pack en /premium para seguir después de la prueba.",
    "6. Escribe /guia en el bot cuando quieras para ver tu siguiente paso."
  ];
  var css = "#dz-sup-b{position:fixed;right:18px;bottom:18px;z-index:99998;background:#d4111e;color:#fff;border:0;border-radius:30px;padding:12px 18px;font:600 15px system-ui,sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.35);cursor:pointer}" +
    "#dz-sup{position:fixed;right:18px;bottom:76px;z-index:99999;width:min(370px,calc(100vw - 36px));max-height:min(560px,calc(100vh - 100px));display:none;flex-direction:column;background:#111;color:#eee;border:1px solid #333;border-radius:14px;overflow:hidden;font:14px/1.45 system-ui,sans-serif;box-shadow:0 10px 40px rgba(0,0,0,.5)}" +
    "#dz-sup header{display:flex;align-items:center;gap:10px;padding:12px 14px;background:#000;border-bottom:2px solid #d4111e;font-weight:700}#dz-sup header img{width:30px;height:30px;border-radius:50%}" +
    "#dz-sup header button{margin-left:auto;background:none;border:0;color:#aaa;font-size:20px;cursor:pointer}" +
    "#dz-log{flex:1;overflow:auto;padding:12px;display:flex;flex-direction:column;gap:8px}.dz-m{padding:9px 12px;border-radius:12px;max-width:88%;white-space:pre-line}.dz-a{background:#222;align-self:flex-start}.dz-u{background:#d4111e;color:#fff;align-self:flex-end}" +
    ".dz-m a{color:#ff6b74}#dz-q{display:flex;flex-wrap:wrap;gap:6px;padding:0 12px 8px}#dz-q button{background:#1c1c1c;color:#ddd;border:1px solid #333;border-radius:16px;padding:5px 10px;font-size:12px;cursor:pointer}" +
    "#dz-f{display:flex;border-top:1px solid #333}#dz-f input{flex:1;background:#111;color:#fff;border:0;padding:12px;font-size:14px;outline:0}#dz-f button{background:#d4111e;color:#fff;border:0;padding:0 16px;font-weight:600;cursor:pointer}";
  function el(t, a, h) { var e = document.createElement(t); for (var k in a) e.setAttribute(k, a[k]); if (h) e.innerHTML = h; return e; }
  function init() {
    document.head.appendChild(el("style", {}, css));
    var b = el("button", { id: "dz-sup-b", "aria-label": T.btn }, "💬 " + T.btn);
    var p = el("div", { id: "dz-sup", role: "dialog" },
      '<header><img src="/daz-performance-logo.jpg" alt="DAZ"><span>' + T.title + '</span><button aria-label="x">×</button></header>' +
      '<div id="dz-log"></div><div id="dz-q"></div><form id="dz-f"><input placeholder="' + T.ph + '" maxlength="300"><button>' + T.send + "</button></form>");
    document.body.appendChild(b); document.body.appendChild(p);
    var log = p.querySelector("#dz-log"), q = p.querySelector("#dz-q"), inp = p.querySelector("input");
    function say(txt, who) { var m = el("div", { "class": "dz-m " + (who || "dz-a") }); if (who) m.textContent = txt; else m.innerHTML = txt; log.appendChild(m); log.scrollTop = log.scrollHeight; }
    function contact() { return T.none + '\n<a href="' + BOT + '" target="_blank" rel="noopener">' + T.tg + '</a> · <a href="mailto:' + MAIL + '">' + T.mail + "</a>"; }
    function answer(txt) {
      var s = txt.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""), best = null, sc = 0;
      FAQ.forEach(function (f) { var n = 0; f.k.forEach(function (k) { if (s.indexOf(k.normalize("NFD").replace(/[̀-ͯ]/g, "")) >= 0) n++; }); if (n > sc) { sc = n; best = f; } });
      say(best ? (EN ? best.en : best.es) + (best.k[0] === "hola" || best.k[0] === "gracias" ? "" : '\n<a href="' + BOT + '" target="_blank" rel="noopener">' + T.tg + "</a>") : contact());
    }
    [T.guide, EN ? "Prices" : "Precios", EN ? "Free trial" : "Prueba gratis", EN ? "Weekly review" : "Revisión semanal", EN ? "Cancel" : "Cancelar", EN ? "Talk to a person" : "Hablar con una persona"].forEach(function (lab, i) {
      var c = el("button", { type: "button" }); c.textContent = lab;
      c.onclick = function () { say(lab, "dz-u"); if (i === 0) say(GUIDE.join("\n") + '\n<a href="' + BOT + '" target="_blank" rel="noopener">' + T.tg + "</a>"); else if (i === 5) say(contact()); else answer(["", "precio", "prueba", "revision", "cancelar"][i]); };
      q.appendChild(c);
    });
    say(T.hi);
    b.onclick = function () { p.style.display = p.style.display === "flex" ? "none" : "flex"; if (p.style.display === "flex") inp.focus(); };
    p.querySelector("header button").onclick = function () { p.style.display = "none"; };
    p.querySelector("form").onsubmit = function (e) { e.preventDefault(); var v = inp.value.trim(); if (!v) return; say(v, "dz-u"); inp.value = ""; setTimeout(function () { answer(v); }, 250); };
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
