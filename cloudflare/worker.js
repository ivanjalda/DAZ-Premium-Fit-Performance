// DAZ Performance · Bot de Telegram (Cloudflare Worker)
// - GET  /subscribers  -> lista de clientes activos (solo con ADMIN_SECRET)
// - POST /stripe       -> aviso de Stripe cuando alguien paga o cancela Premium
// - POST /             -> webhook de Telegram (/start, /plan, /stop, /premium, /revision, /guia, /ayuda, /peso)
//                         y en inglés para EE. UU.: /review, /guide, /help, /weight (peso en lb por defecto en inglés)
//   + atención al cliente automática y revisión semanal (peso, sueño, agua, entrenos, energía, dieta, notas)
const WEB = "https://dazperformance.com";
const PREMIUM = "https://dazperformance.com/premium.html";
const PERFIL = "https://dazperformance.com/perfil.html";
const PAY_URL = "https://buy.stripe.com/fZueVefzC9yI0I66iq1gY2W";
const TRIAL_DAYS = 7;
const payLink = (chatId) => `${PAY_URL}?client_reference_id=${chatId}`;
// Packs: enlace de pago de Stripe -> pack
const PACK_URLS = {
  full: PAY_URL,
  entreno: "https://buy.stripe.com/cNi3cw87acKU8ay22a1gZ0X",
  nutricion: "https://buy.stripe.com/4gM8wQ7365is9eC5em1gZ0Y",
  suplementos: "https://buy.stripe.com/9B614oafibGQbmKgX41gZ0Z",
};
const PACK_BY_PLINK = {
  plink_1UgRmjLJVU4oTPuXB9gN3N71: "entreno",
  plink_1UgRoJLJVU4oTPuXNy5YWwMI: "nutricion",
  plink_1UgRpiLJVU4oTPuXBHIyytKy: "suplementos",
};
const PACK_NAMES = {
  full: { es: "⭐ Pack Completo", en: "⭐ Complete Pack" },
  entreno: { es: "🏋️ Pack Entrenamiento", en: "🏋️ Training Pack" },
  nutricion: { es: "🍽️ Pack Nutrición", en: "🍽️ Nutrition Pack" },
  suplementos: { es: "💊 Pack Suplementos", en: "💊 Supplements Pack" },
};
const packLink = (p, chatId) => `${PACK_URLS[p]}?client_reference_id=${chatId}`;
// Peso: siempre se guarda en kg; en inglés (EE. UU.) se enseña y se escribe en lb.
const LB_PER_KG = 2.20462;
const weightText = (kg, L) => {
  const v = Math.round((parseFloat(kg) || 80) * 10) / 10;
  return L === "en" ? `${Math.round(v * LB_PER_KG)} lb (${v} kg)` : `${v} kg`;
};
// Sin unidad: en español kg; en inglés lb, salvo que el número en kg esté mucho más
// cerca del último peso guardado (p. ej. alguien de EE. UU. que usa kilos y escribe 82).
function parseWeight(t, L, prevKg) {
  const x = String(t).toLowerCase().replace(",", ".").trim();
  const v = parseFloat(x.replace(/[^0-9.]/g, " ").trim().split(/\s+/)[0]);
  if (!isFinite(v)) return null;
  const isKg = /kg|kilo/.test(x);
  const isLb = /lb|pound|libra/.test(x);
  let kg = isKg ? v : (isLb || L === "en") ? v / LB_PER_KG : v;
  const prev = parseFloat(prevKg);
  if (!isKg && !isLb && L === "en" && isFinite(prev) && prev > 0 && Math.abs(v - prev) < Math.abs(kg - prev)) kg = v;
  return kg >= 35 && kg <= 250 ? Math.round(kg * 10) / 10 : null;
}
const userPacks = (u) => { const s = new Set(u.packs || []); if (u.premium) s.add("full"); return [...s]; };
function packsMenu(L, chatId) {
  return L === "en"
    ? `⭐ DAZ Performance packs (cancel anytime):\n\n🏋️ Training · €2.99/mo\nEvery routine + your daily session\n👉 ${packLink("entreno", chatId)}\n\n🍽️ Nutrition · €2.99/mo\nDaily meal plan in grams + macros\n👉 ${packLink("nutricion", chatId)}\n\n💊 Supplements · €1.99/mo\nYour stack with doses and timing\n👉 ${packLink("suplementos", chatId)}\n\n⭐ COMPLETE · €4.99/mo (all 3, save €2.98)\n\nBilled in euros; your bank converts it to dollars.\n👉 ${packLink("full", chatId)}`
    : `⭐ Packs DAZ Performance (cancela cuando quieras):\n\n🏋️ Entrenamiento · 2,99 €/mes\nTodas las rutinas + tu sesión diaria\n👉 ${packLink("entreno", chatId)}\n\n🍽️ Nutrición · 2,99 €/mes\nTu menú diario en gramos + macros\n👉 ${packLink("nutricion", chatId)}\n\n💊 Suplementos · 1,99 €/mes\nTu stack con dosis y horario\n👉 ${packLink("suplementos", chatId)}\n\n⭐ COMPLETO · 4,99 €/mes (los 3, ahorras 2,98 €)\n👉 ${packLink("full", chatId)}`;
}

const SPLITS = {
  ppl6: { es: "Push / Pull / Legs · 6 días", en: "Push / Pull / Legs · 6 days" },
  ul4: { es: "Torso / Pierna · 4 días", en: "Upper / Lower · 4 days" },
  fb3: { es: "Full Body · 3 días", en: "Full Body · 3 days" },
  spec_arms: { es: "Brazos y Hombros · 5 días", en: "Arms & Shoulders · 5 days" },
  spec_legs: { es: "Pierna y Glúteo · 5 días", en: "Legs & Glutes · 5 days" },
};
const GOALS = {
  volumen: { es: "Volumen / Hipertrofia", en: "Lean Bulk / Hypertrophy" },
  definicion: { es: "Definición / Perder grasa", en: "Fat Loss / Cut" },
  recomposicion: { es: "Recomposición", en: "Recomposition" },
};

function parseStart(payload) {
  // formato: idioma_programa_peso_objetivo  (el programa puede llevar "_", p. ej. spec_arms)
  const p = String(payload || "").trim().split("_").filter(Boolean);
  if (p.length < 4) return null;
  const lang = p[0] === "en" ? "en" : "es";
  const goal = GOALS[p[p.length - 1]] ? p[p.length - 1] : "volumen";
  let weight = parseFloat(p[p.length - 2]);
  if (!isFinite(weight)) weight = 80;
  weight = Math.max(40, Math.min(220, weight));
  const split = p.slice(1, -2).join("_");
  return { lang, split: SPLITS[split] ? split : "ppl6", weight: String(weight), goal };
}

async function tg(env, method, body) {
  return fetch(`https://api.telegram.org/bot${env.TELEGRAM_TOKEN}/${method}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

function send(env, chatId, text) {
  return tg(env, "sendMessage", { chat_id: chatId, text, disable_web_page_preview: true });
}

function status(u) {
  const L = u.lang === "en" ? "en" : "es";
  const ps = userPacks(u);
  if (ps.length) return ps.map((p) => PACK_NAMES[p][L]).join(" + ") + (L === "en" ? " active" : " activo");
  const left = Math.ceil(TRIAL_DAYS - (Date.now() - Date.parse(u.created || Date.now())) / 86400000);
  if (left > 0) return L === "en" ? `🎁 Free trial: ${left} day(s) left` : `🎁 Prueba gratis: te quedan ${left} día(s)`;
  return L === "en" ? "🔒 Trial ended — /premium to choose your pack" : "🔒 Prueba terminada — /premium para elegir tu pack";
}

function summary(u) {
  const L = u.lang === "en" ? "en" : "es";
  const kcalF = { volumen: 35, definicion: 26, recomposicion: 30 }[u.goal] || 32;
  const w = parseFloat(u.weight) || 80;
  const kcal = Math.round((w * kcalF) / 50) * 50;
  const prot = Math.round(w * 2);
  if (L === "en") {
    return `🔥 DAZ PERFORMANCE — ACCOUNT LINKED\n\nWelcome, ${u.name}.\n• Program: ${SPLITS[u.split].en}\n• Goal: ${GOALS[u.goal].en}\n• Weight: ${weightText(w, "en")}\n• Daily target: ~${kcal} kcal · ${prot} g protein\n• ${status(u)}\n\nEvery morning you'll get your exact session here (or a recovery plan on rest days).\n\nEvery Sunday: weekly review to adjust your plan (/review)\nCommands: /guide your guide · /weight 180 update your weight (lb) · /help help · /premium packs\nChange your data: ${PERFIL}\n\n⭐ Packs from €1.99/month — send /premium · Complete Pack €4.99 → ${payLink(u.chat_id)}`;
  }
  return `🔥 DAZ PERFORMANCE — CUENTA VINCULADA\n\nBienvenido, ${u.name}.\n• Programa: ${SPLITS[u.split].es}\n• Objetivo: ${GOALS[u.goal].es}\n• Peso: ${w} kg\n• Objetivo diario: ~${kcal} kcal · ${prot} g de proteína\n• ${status(u)}\n\nCada mañana recibirás aquí tu sesión exacta del día (o tu plan de recuperación en días de descanso).\n\nCada domingo: revisión semanal para ajustar tu plan (/revision)\nComandos: /guia tu guía · /ayuda ayuda · /premium packs\nCambiar tus datos: ${PERFIL}\n\n⭐ Packs desde 1,99 €/mes — escribe /premium · Pack Completo 4,99 € → ${payLink(u.chat_id)}`;
}

async function verifyStripe(env, raw, header) {
  if (!env.STRIPE_WEBHOOK_SECRET || !header) return false;
  const parts = Object.fromEntries(header.split(",").map((kv) => kv.split("=")));
  if (!parts.t || !parts.v1) return false;
  if (Math.abs(Date.now() / 1000 - Number(parts.t)) > 600) return false;
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(env.STRIPE_WEBHOOK_SECRET),
    { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(`${parts.t}.${raw}`));
  const hex = [...new Uint8Array(sig)].map((b) => b.toString(16).padStart(2, "0")).join("");
  const sigs = header.split(",").filter((x) => x.startsWith("v1=")).map((x) => x.slice(3));
  return sigs.includes(hex);
}

async function handleStripe(request, env) {
  const raw = await request.text();
  if (!(await verifyStripe(env, raw, request.headers.get("Stripe-Signature")))) {
    return new Response("Bad signature", { status: 400 });
  }
  const event = JSON.parse(raw);
  const obj = event.data && event.data.object ? event.data.object : {};
  if (event.type === "checkout.session.completed") {
    const chatId = obj.client_reference_id;
    const pack = PACK_BY_PLINK[obj.payment_link] || "full";
    if (chatId && /^-?\d+$/.test(chatId)) {
      const key = `user_${chatId}`;
      const user = (await env.DAZ_USERS.get(key, "json")) || { chat_id: Number(chatId), name: "Atleta", lang: "es", split: "ppl6", weight: "80", goal: "volumen", created: new Date().toISOString() };
      const ps = new Set(user.packs || []);
      ps.add(pack);
      user.packs = [...ps];
      if (pack === "full") user.premium = true;
      user.active = true;
      user.premium_since = user.premium_since || new Date().toISOString();
      await env.DAZ_USERS.put(key, JSON.stringify(user));
      if (obj.subscription) await env.DAZ_USERS.put(`sub_${obj.subscription}`, JSON.stringify({ chatId: String(chatId), pack }));
      const L = user.lang === "en" ? "en" : "es";
      await send(env, chatId, L === "en"
        ? `✅ ${PACK_NAMES[pack].en} activated! You'll get it every morning here. Thank you 💪`
        : `✅ ¡${PACK_NAMES[pack].es} activado! Lo recibirás aquí cada mañana. Gracias 💪`);
    }
    await send(env, OWNER_ID, `💰 NUEVA SUSCRIPCIÓN\n👤 ${chatId ? ((await env.DAZ_USERS.get(`user_${chatId}`, "json")) || {}).name || "Cliente" : "Cliente"}\n📦 ${PACK_NAMES[pack] ? PACK_NAMES[pack].es : pack}\n💶 ${obj.amount_total ? (obj.amount_total / 100).toFixed(2) + " €" : ""}`);
  } else if (event.type === "customer.subscription.deleted") {
    const raw = await env.DAZ_USERS.get(`sub_${obj.id}`);
    if (raw) {
      let info;
      try { info = JSON.parse(raw); } catch (e) { info = { chatId: raw, pack: "full" }; }
      if (typeof info !== "object" || info === null) info = { chatId: String(raw), pack: "full" };
      const key = `user_${info.chatId}`;
      const user = await env.DAZ_USERS.get(key, "json");
      if (user) {
        user.packs = (user.packs || []).filter((p) => p !== info.pack);
        if (info.pack === "full") user.premium = false;
        await env.DAZ_USERS.put(key, JSON.stringify(user));
        const L = user.lang === "en" ? "en" : "es";
        await send(env, info.chatId, L === "en"
          ? `Your ${PACK_NAMES[info.pack].en} has ended. Come back anytime: /premium`
          : `Tu ${PACK_NAMES[info.pack].es} ha terminado. Puedes volver cuando quieras: /premium`);
        await send(env, OWNER_ID, `👋 BAJA: ${user.name || "Cliente"} ha cancelado ${PACK_NAMES[info.pack] ? PACK_NAMES[info.pack].es : info.pack}`);
      }
    }
  }
  return new Response("OK");
}

const OWNER_ID = "5568511513"; // chat privado del dueño: recibe las dudas que el bot no sabe responder

// ===================== PANEL DEL DUEÑO (Telegram) =====================
function hoyES() {
  return new Date().toLocaleDateString("en-CA", { timeZone: "Europe/Madrid" });
}

async function countSubs(env) {
  let total = 0, pago = 0, cursor;
  const packs = {};
  do {
    const list = await env.DAZ_USERS.list({ prefix: "user_", cursor });
    for (const k of list.keys) {
      const u = await env.DAZ_USERS.get(k.name, "json");
      if (!u || !u.active) continue;
      total++;
      const ps = userPacks(u);
      if (ps.length) { pago++; ps.forEach((p) => { packs[p] = (packs[p] || 0) + 1; }); }
    }
    cursor = list.list_complete ? null : list.cursor;
  } while (cursor);
  return { total, pago, packs };
}

async function ownerStatus(env) {
  const d = hoyES();
  const pub = (await env.DAZ_USERS.get(`pub_${d}`, "json")) || {};
  const s = await countSubs(env);
  const packs = Object.entries(s.packs).map(([k, v]) => `   • ${PACK_NAMES[k] ? PACK_NAMES[k].es : k}: ${v}`).join("\n");
  const est = { yes: "✅ sale ya", no: "🚫 cancelada" }[pub.status] || "⏳ sale sola 2 horas después de la vista previa (si no pulsas 🚫 No publicar)";
  return `📊 DAZ PERFORMANCE · ESTADO\n\n👥 Usuarios activos: ${s.total}\n💳 De pago: ${s.pago}${packs ? "\n" + packs : ""}\n📲 Publicación de hoy: ${est}\n\nPuedes escribirme normal: "¿cuántos suscriptores tengo?", "no publiques hoy", "publica ya", "estado".`;
}

async function setPub(env, date, status) {
  const cur = (await env.DAZ_USERS.get(`pub_${date}`, "json")) || {};
  cur.status = status; cur.at = new Date().toISOString();
  await env.DAZ_USERS.put(`pub_${date}`, JSON.stringify(cur), { expirationTtl: 60 * 86400 });
}

// Google retira modelos para cuentas nuevas (404): se prueban en orden; GEMINI_MODELS (separados por comas) los cambia.
const MODELOS_GEMINI = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite", "gemini-flash-lite-latest", "gemini-flash-latest"];

async function askGemini(env, question, context) {
  if (!env.GEMINI_API_KEY) return null;
  const modelos = [...new Set([...String(env.GEMINI_MODELS || "").split(",").map((m) => m.trim()).filter(Boolean), ...MODELOS_GEMINI])];
  for (const modelo of modelos) {
    try {
      const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${modelo}:generateContent?key=${env.GEMINI_API_KEY}`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ contents: [{ parts: [{ text: `Eres el asistente del dueño de DAZ Performance (web de fitness con suscripciones y bot de Telegram). Responde en español sencillo, breve y en positivo. Datos actuales:\n${context}\n\nMensaje del dueño: ${question}` }] }] }),
      });
      if (!r.ok) {
        if ([400, 403, 404, 429, 500, 503].includes(r.status)) continue; // modelo retirado, sin cuota u ocupado
        return null;
      }
      const j = await r.json();
      return j.candidates[0].content.parts[0].text.slice(0, 3500);
    } catch (e) { return null; }
  }
  return null;
}

async function ownerChat(env, text) {
  const t = text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  const d = hoyES();
  if (/estado|como va|resumen|motor|funciona|panel/.test(t)) return ownerStatus(env);
  if (/no (publiques|publicar|subas)|cancela|para (la )?publicacion|hoy no/.test(t)) {
    await setPub(env, d, "no");
    return "🚫 Cancelada: la publicación de hoy no saldrá.";
  }
  if (/^(si|vale|ok|dale)\b|publica|aprueb|adelante/.test(t)) {
    await setPub(env, d, "yes");
    return "✅ Perfecto: la publicación de hoy sale en la próxima hora en Facebook e Instagram, sin esperar las 2 horas.";
  }
  if (/suscri|cliente|usuario|ventas|cuant/.test(t)) {
    const s = await countSubs(env);
    const packs = Object.entries(s.packs).map(([k, v]) => `• ${PACK_NAMES[k] ? PACK_NAMES[k].es : k}: ${v}`).join("\n");
    return `👥 Usuarios activos: ${s.total}\n💳 Suscripciones de pago: ${s.pago}${packs ? "\n" + packs : ""}`;
  }
  const g = await askGemini(env, text, await ownerStatus(env));
  if (g) return g;
  return `🤖 Te entiendo con frases como:\n• "estado" o "¿cómo va?"\n• "¿cuántos suscriptores tengo?"\n• "no publiques hoy" / "publica ya"\n• /r ID mensaje → responder a un cliente\n\nCada día reviso la publicación sola y te mando la vista previa con el botón 🚫 No publicar. Si no lo pulsas, sale sola a las 2 horas. Te aviso de lo publicado, de cada nueva suscripción y de cualquier fallo.`;
}

async function handleOwnerApi(request, env, url) {
  if (request.headers.get("Authorization") !== `Bearer ${env.ADMIN_SECRET}`) return new Response("Unauthorized", { status: 401 });
  if (url.pathname === "/owner/approval" && request.method === "GET") {
    const d = url.searchParams.get("date") || hoyES();
    const pub = (await env.DAZ_USERS.get(`pub_${d}`, "json")) || {};
    return new Response(JSON.stringify({ date: d, status: pub.status || "none" }), { headers: { "Content-Type": "application/json" } });
  }
  const body = await request.json().catch(() => ({}));
  if (url.pathname === "/owner/approval") {
    const d = body.date || hoyES();
    const cur = (await env.DAZ_USERS.get(`pub_${d}`, "json")) || {};
    if (cur.status && cur.status !== "pending") return new Response(JSON.stringify(cur));
    const caption = `📲 Publicación del ${d} · DAZ Performance\nFacebook + Instagram\n\n${(body.caption || "").slice(0, 650)}\n\n✅ Revisada. Sale sola en 2 horas.\nSi no la quieres, pulsa 🚫 No publicar.`;
    const kb = { inline_keyboard: [[{ text: "🚫 No publicar", callback_data: `pub_no_${d}` }]] };
    if (body.video) await tg(env, "sendVideo", { chat_id: OWNER_ID, video: body.video, caption: "🎬 Vídeo de hoy" });
    const r = await tg(env, "sendPhoto", { chat_id: OWNER_ID, photo: body.image, caption, reply_markup: kb });
    if (!r.ok) await tg(env, "sendMessage", { chat_id: OWNER_ID, text: caption, reply_markup: kb });
    await env.DAZ_USERS.put(`pub_${d}`, JSON.stringify({ status: "pending", at: new Date().toISOString() }), { expirationTtl: 60 * 86400 });
    return new Response(JSON.stringify({ status: "pending" }));
  }
  if (url.pathname === "/owner/notify") {
    if (body.text) await send(env, OWNER_ID, String(body.text).slice(0, 3900));
    return new Response("OK");
  }
  return new Response("Not found", { status: 404 });
}

// Botón "🚫 No publicar" de la vista previa (pub_no_FECHA o veto_FECHA): la cancela para siempre.
// pub_yes_FECHA solo llega de mensajes antiguos con el botón ✅ Sí.
async function handleCallback(env, cq) {
  const data = cq.data || "";
  const m = data.match(/^(pub_yes|pub_no|veto)_(\d{4}-\d{2}-\d{2})$/);
  if (!m || String(cq.from.id) !== OWNER_ID) {
    await tg(env, "answerCallbackQuery", { callback_query_id: cq.id });
    return;
  }
  const d = m[2];
  const chat_id = cq.message.chat.id, message_id = cq.message.message_id;
  if (m[1] === "pub_yes") {
    await setPub(env, d, "yes");
    await tg(env, "answerCallbackQuery", { callback_query_id: cq.id, text: "✅ Sale en la próxima hora" });
    await tg(env, "editMessageReplyMarkup", { chat_id, message_id, reply_markup: { inline_keyboard: [] } });
    return;
  }
  await setPub(env, d, "no");
  const txt = `🚫 Cancelada · la publicación del ${d} no saldrá.`;
  await tg(env, "answerCallbackQuery", { callback_query_id: cq.id, text: "🚫 Cancelada" });
  const r = cq.message.photo || cq.message.video
    ? await tg(env, "editMessageCaption", { chat_id, message_id, caption: txt, reply_markup: { inline_keyboard: [] } })
    : await tg(env, "editMessageText", { chat_id, message_id, text: txt, reply_markup: { inline_keyboard: [] } });
  if (!r.ok) await tg(env, "editMessageReplyMarkup", { chat_id, message_id, reply_markup: { inline_keyboard: [[{ text: "🚫 Cancelada", callback_data: "ok" }]] } });
}

const DAYS_BY_SPLIT = { ppl6: 6, ul4: 4, fb3: 3, spec_arms: 5, spec_legs: 5 };

function sendKb(env, chatId, text, rows) {
  return tg(env, "sendMessage", { chat_id: chatId, text, disable_web_page_preview: true,
    reply_markup: { keyboard: rows.map((r) => r.map((t) => ({ text: t }))), resize_keyboard: true, one_time_keyboard: true } });
}
function sendClean(env, chatId, text) {
  return tg(env, "sendMessage", { chat_id: chatId, text, disable_web_page_preview: true, reply_markup: { remove_keyboard: true } });
}

// ---------- Revisión semanal ----------
const CHECKIN = [
  { id: "weight", es: "⚖️ 1/7 · ¿Cuánto pesas hoy? Escribe solo el número en kg (por ejemplo 81.5); si usas libras, añade lb (por ejemplo 180 lb).", en: "⚖️ 1/7 · What do you weigh today? Type the number in lb (e.g. 180), or add kg if you use kilos (e.g. 81.5 kg).", kb: null },
  { id: "sleep", es: "😴 2/7 · ¿Cuántas horas duermes de media?", en: "😴 2/7 · How many hours do you sleep on average?", kb: [["5", "6", "7"], ["8", "9+"]] },
  { id: "water", es: "💧 3/7 · ¿Cuánta agua bebes al día?", en: "💧 3/7 · How much water do you drink a day?", kb: [["<1 L", "1-2 L"], ["2-3 L", "3+ L"]] },
  { id: "workouts", es: "🏋️ 4/7 · ¿Cuántos entrenamientos completaste esta semana?", en: "🏋️ 4/7 · How many workouts did you complete this week?", kb: [["0", "1", "2", "3"], ["4", "5", "6", "7"]] },
  { id: "energy", es: "⚡ 5/7 · ¿Cómo te has sentido de energía y recuperación? (1 = fatal, 5 = genial)", en: "⚡ 5/7 · How were your energy and recovery? (1 = awful, 5 = great)", kb: [["1", "2", "3", "4", "5"]] },
  { id: "diet", es: "🍽️ 6/7 · ¿Cuánto has cumplido la dieta?", en: "🍽️ 6/7 · How well did you stick to the diet?", kb: [["<50%", "50-75%"], ["75-90%", "90%+"]] },
  { id: "notes", es: "📝 7/7 · ¿Algo que mejorar o comentar? (molestias, ejercicios, comidas, horarios…). Si todo va bien escribe: no", en: "📝 7/7 · Anything to improve or tell us? (pain, exercises, meals, schedule…). If all good type: no", kb: null },
];

function parseAnswer(id, t) {
  const x = String(t).replace(",", ".").trim();
  if (id === "weight") { const v = parseFloat(x); return isFinite(v) && v >= 35 && v <= 250 ? Math.round(v * 10) / 10 : null; }
  if (id === "sleep") { const v = parseFloat(x); return isFinite(v) && v >= 2 && v <= 14 ? v : null; }
  if (id === "water") { if (x.startsWith("<")) return 0.8; if (x.startsWith("1")) return 1.5; if (x.startsWith("2")) return 2.5; if (x.startsWith("3")) return 3.2; const v = parseFloat(x); return isFinite(v) && v > 0 && v < 10 ? v : null; }
  if (id === "workouts") { const v = parseInt(x, 10); return isFinite(v) && v >= 0 && v <= 14 ? v : null; }
  if (id === "energy") { const v = parseInt(x, 10); return v >= 1 && v <= 5 ? v : null; }
  if (id === "diet") { if (x.startsWith("<")) return 0.4; if (x.startsWith("50")) return 0.62; if (x.startsWith("75")) return 0.83; if (x.startsWith("90")) return 0.95; const v = parseFloat(x); return isFinite(v) && v >= 0 && v <= 100 ? v / 100 : null; }
  if (id === "notes") return x.slice(0, 500);
  return x;
}

function weeklyReport(u, a) {
  const L = u.lang === "en" ? "en" : "es";
  const hist = u.history || [];
  const prev = hist.length ? hist[hist.length - 1].weight : parseFloat(u.weight);
  const diff = Math.round((a.weight - prev) * 10) / 10;
  let adj = u.kcal_adj || 0, change = 0;
  if (hist.length) {
    if (u.goal === "volumen") { if (diff < 0.1) change = 150; else if (diff > 0.5) change = -100; }
    else if (u.goal === "definicion") { if (diff > -0.3) change = -150; else if (diff < -1.0) change = 100; }
    else { if (diff > 0.4) change = -100; else if (diff < -0.6) change = 100; }
  }
  adj = Math.max(-600, Math.min(600, adj + change));
  const waterTarget = Math.round(a.weight * 0.035 * 10) / 10;
  const planned = DAYS_BY_SPLIT[u.split] || 4;
  const sTrain = Math.min(1, a.workouts / planned), sSleep = Math.min(1, a.sleep / 8), sWater = Math.min(1, a.water / waterTarget);
  const score = Math.round((sTrain * 0.3 + a.diet * 0.3 + sSleep * 0.2 + sWater * 0.1 + (a.energy / 5) * 0.1) * 100);
  const deload = a.energy <= 2;
  const t = [];
  if (L === "en") {
    t.push(`📊 DAZ PERFORMANCE · WEEKLY REVIEW`, ``, `🏅 Weekly score: ${score}/100`);
    t.push(`⚖️ Weight: ${weightText(a.weight, "en")} (${diff >= 0 ? "+" : ""}${Math.round(diff * LB_PER_KG * 10) / 10} lb vs last week)`);
    t.push(`🏋️ Workouts: ${a.workouts}/${planned}${a.workouts >= planned ? " ✅" : " — aim for all " + planned + " next week"}`);
    t.push(`😴 Sleep: ${a.sleep} h${a.sleep < 7 ? " ⚠️ target 7-9 h: same bedtime every day, no screens 30 min before" : " ✅"}`);
    t.push(`💧 Water: ${a.water} L${a.water < waterTarget ? ` ⚠️ your target is ${waterTarget} L/day: one big glass with every meal` : " ✅"}`);
    t.push(`🍽️ Diet: ${Math.round(a.diet * 100)}%${a.diet < 0.75 ? " ⚠️ prepare tomorrow's meals the night before" : " ✅"}`);
    t.push(``, `🔧 NEXT WEEK'S ADJUSTMENT`);
    t.push(change ? `• Calories ${change > 0 ? "+" : ""}${change} kcal/day (total adjustment ${adj >= 0 ? "+" : ""}${adj})` : `• Calories: keep them — you're on track`);
    t.push(deload ? `• Recovery week: 1 set less per exercise and stop 2 reps short of failure` : `• Progression: +5 lb (2.5 kg) or +1 rep on your main lifts`);
    if (a.notes && !/^no\b/i.test(a.notes)) t.push(`• Your note has been passed to the team: "${a.notes.slice(0, 120)}"`);
    t.push(``, `Your new plan arrives tomorrow morning. Keep going 💪`);
  } else {
    t.push(`📊 DAZ PERFORMANCE · REVISIÓN SEMANAL`, ``, `🏅 Puntuación de la semana: ${score}/100`);
    t.push(`⚖️ Peso: ${a.weight} kg (${diff >= 0 ? "+" : ""}${diff} kg respecto a la semana pasada)`);
    t.push(`🏋️ Entrenos: ${a.workouts}/${planned}${a.workouts >= planned ? " ✅" : " — la semana que viene a por los " + planned}`);
    t.push(`😴 Sueño: ${a.sleep} h${a.sleep < 7 ? " ⚠️ objetivo 7-9 h: misma hora de dormir cada día y nada de pantallas 30 min antes" : " ✅"}`);
    t.push(`💧 Agua: ${a.water} L${a.water < waterTarget ? ` ⚠️ tu objetivo son ${waterTarget} L/día: un vaso grande con cada comida` : " ✅"}`);
    t.push(`🍽️ Dieta: ${Math.round(a.diet * 100)}%${a.diet < 0.75 ? " ⚠️ deja preparadas las comidas del día siguiente por la noche" : " ✅"}`);
    t.push(``, `🔧 AJUSTE PARA LA SEMANA QUE VIENE`);
    t.push(change ? `• Calorías ${change > 0 ? "+" : ""}${change} kcal/día (ajuste total ${adj >= 0 ? "+" : ""}${adj})` : `• Calorías: se mantienen, vas en el buen camino`);
    t.push(deload ? `• Semana de recuperación: 1 serie menos por ejercicio y parar 2 repeticiones antes del fallo` : `• Progresión: +2,5 kg o +1 repetición en tus ejercicios principales`);
    if (a.notes && !/^no\b/i.test(a.notes)) t.push(`• Tu comentario ha llegado al equipo: "${a.notes.slice(0, 120)}"`);
    t.push(``, `Tu nuevo plan llega mañana por la mañana. ¡A por ello! 💪`);
  }
  return { text: t.join("\n"), adj, deload, score };
}

async function checkinStep(env, u, key, text) {
  const L = u.lang === "en" ? "en" : "es";
  const st = u.checkin;
  const q = CHECKIN[st.step];
  const val = q.id === "weight" ? parseWeight(text, L, u.weight) : parseAnswer(q.id, text);
  if (val === null) {
    await (q.kb ? sendKb(env, u.chat_id, (L === "en" ? "I didn't get that 🙂 " : "No lo he entendido 🙂 ") + q[L], q.kb) : send(env, u.chat_id, (L === "en" ? "I didn't get that 🙂 " : "No lo he entendido 🙂 ") + q[L]));
    return;
  }
  st.data[q.id] = val;
  st.step += 1;
  if (st.step < CHECKIN.length) {
    const n = CHECKIN[st.step];
    u.checkin = st;
    await env.DAZ_USERS.put(key, JSON.stringify(u));
    await (n.kb ? sendKb(env, u.chat_id, n[L], n.kb) : sendClean(env, u.chat_id, n[L]));
    return;
  }
  const a = st.data;
  const r = weeklyReport(u, a);
  u.history = [...(u.history || []), { date: new Date().toISOString().slice(0, 10), ...a, score: r.score }].slice(-26);
  u.weight = String(a.weight);
  u.kcal_adj = r.adj;
  u.deload = r.deload;
  u.last_checkin = new Date().toISOString();
  delete u.checkin;
  await env.DAZ_USERS.put(key, JSON.stringify(u));
  await sendClean(env, u.chat_id, r.text);
  const notes = a.notes && !/^no\b/i.test(a.notes) ? `\n📝 ${a.notes}` : "";
  await send(env, OWNER_ID, `📋 Revisión semanal · ${u.name} (id ${u.chat_id})\n⚖️ ${a.weight} kg · 😴 ${a.sleep} h · 💧 ${a.water} L · 🏋️ ${a.workouts} entrenos · ⚡ ${a.energy}/5 · 🍽️ ${Math.round(a.diet * 100)}% · 🏅 ${r.score}/100${notes}\nResponder: /r ${u.chat_id} tu mensaje`);
}

// ---------- Atención al cliente ----------
const FAQ = [
  { k: ["hola", "buenas", "buenos dias", "buenos días", "hello", "hey", "hi "], es: "👋 ¡Hola! Soy el asistente de DAZ Performance. Escribe tu pregunta o usa /guia para ver tu guía personal y /revision para tu revisión semanal.", en: "👋 Hi! I'm the DAZ Performance assistant. Type your question or use /guide for your personal guide and /review for your weekly review." },
  { k: ["gracias", "thank"], es: "🙌 ¡A ti! Seguimos. Mañana tienes tu plan a primera hora.", en: "🙌 Thank you! Your plan arrives tomorrow morning." },
  { k: ["precio", "cuesta", "cuanto", "cuánto", "pack", "price", "cost"], es: "💶 Packs: 🏋️ Entrenamiento 2,99 €/mes · 🍽️ Nutrición 2,99 €/mes · 💊 Suplementos 1,99 €/mes · ⭐ Completo 4,99 €/mes (los 3). Escribe /premium para ver tus enlaces de pago.", en: "💶 Packs: 🏋️ Training €2.99/mo · 🍽️ Nutrition €2.99/mo · 💊 Supplements €1.99/mo · ⭐ Complete €4.99/mo (all 3). Billed in euros; your bank converts it to dollars. Send /premium for your payment links." },
  { k: ["cancel", "baja", "darme de baja", "anular", "unsubscribe"], es: "🔓 Puedes cancelar cuando quieras, sin permanencia. Escríbenos a contacto@dazperformance.com con el correo con el que pagaste y lo cancelamos ese mismo día. Para pausar solo los mensajes: /stop", en: "🔓 Cancel anytime, no commitment. Email contacto@dazperformance.com with the email you paid with and we cancel it the same day. To pause messages only: /stop" },
  { k: ["pago", "pagar", "tarjeta", "factura", "cobro", "payment", "card", "invoice", "charge"], es: "💳 Los pagos son seguros con Stripe (tarjeta, Apple Pay, Google Pay). La factura te llega por correo al pagar. Si ves un cobro que no reconoces, escríbenos a contacto@dazperformance.com.", en: "💳 Payments are secure with Stripe (card, Apple Pay, Google Pay). The invoice reaches your email. For any unknown charge, email contacto@dazperformance.com." },
  { k: ["cambiar", "objetivo", "dias", "días", "rutina distinta", "change", "goal", "days"], es: `✏️ Para cambiar objetivo o días de entreno, entra en ${PERFIL}, elige los nuevos datos y pulsa de nuevo "Activar en Telegram". Para actualizar solo el peso escribe por ejemplo: /peso 82.5`, en: `✏️ To change goal or training days go to ${PERFIL}, choose the new data and tap "Activate on Telegram" again. To update only your weight type e.g.: /weight 180 (lb) or /weight 82 kg` },
  { k: ["gratis", "prueba", "trial", "free"], es: "🎁 Tienes 7 días gratis con el plan completo desde que te apuntas. Después eliges el pack que quieras con /premium.", en: "🎁 You get 7 free days of the full plan from sign-up. Then choose your pack with /premium." },
  { k: ["hora", "cuando llega", "cuándo", "no me llega", "no recibo", "time", "not receiving"], es: "⏰ Tu plan llega cada mañana sobre las 7:00 (hora de España). Si un día no te llega, escribe /plan para comprobar tus datos o /start para reactivar los envíos.", en: "⏰ Your plan arrives every morning around 7:00 Spain time (about 1 a.m. in New York), so it is waiting when you wake up. If it doesn't, send /plan to check your data or /start to reactivate." },
  { k: ["vegetarian", "vegano", "vegan", "alergia", "intoleran", "lactosa", "gluten", "allerg"], es: "🥗 Dinos tu caso en una frase (por ejemplo: vegetariano, sin lactosa) y el equipo adapta tu menú. Te contestamos en menos de 24 h.", en: "🥗 Tell us your case in one sentence (e.g. vegetarian, lactose-free) and the team adapts your menu. We reply within 24 h.", fw: true },
  { k: ["dolor", "lesion", "lesión", "molestia", "duele", "pain", "injur"], es: "🩺 Si hay dolor, para ese ejercicio y no fuerces. Si dura más de unos días o es intenso, consulta con un médico o fisioterapeuta. Hemos pasado tu mensaje al equipo para adaptar tu rutina.", en: "🩺 If there's pain, stop that exercise and don't push. If it lasts several days or is intense, see a doctor or physio. We've passed your message to the team to adapt your routine.", fw: true },
  { k: ["creatina", "proteina", "proteína", "suplement", "creatine", "protein"], es: "💊 Base con evidencia: creatina 3-5 g al día, proteína whey si no llegas a tu proteína diaria, cafeína antes de entrenar y vitamina D si te da poco el sol. Con el Pack Suplementos recibes dosis y horario a tu medida cada día.", en: "💊 Evidence-based basics: creatine 3-5 g/day, whey if you don't reach your daily protein, caffeine pre-workout and vitamin D if you get little sun. The Supplements Pack gives you personal doses and timing daily." },
  { k: ["revision", "revisión", "check", "progreso", "progress"], es: "📋 Cada domingo te hacemos una revisión semanal (peso, sueño, agua, entrenos, energía y dieta) y ajustamos tu plan. Puedes hacerla cuando quieras con /revision", en: "📋 Every Sunday we run a weekly review (weight, sleep, water, workouts, energy, diet) and adjust your plan. Do it anytime with /review" },
];

function faqAnswer(text, L) {
  const t = text.toLowerCase();
  for (const f of FAQ) if (f.k.some((k) => t.includes(k))) return f;
  return null;
}

function guide(u, L) {
  const created = Date.parse(u.created || Date.now());
  const left = Math.ceil(TRIAL_DAYS - (Date.now() - created) / 86400000);
  const ps = userPacks(u);
  const hasCheck = (u.history || []).length > 0;
  const lines = L === "en" ? [
    `🧭 YOUR DAZ PERFORMANCE GUIDE, ${u.name}`, ``,
    `✅ 1. Profile set up: ${SPLITS[u.split] ? SPLITS[u.split].en : u.split} · ${GOALS[u.goal] ? GOALS[u.goal].en : u.goal} · ${weightText(u.weight, "en")}`,
    `✅ 2. Telegram connected: your plan arrives every morning`,
    `${hasCheck ? "✅" : "⏳"} 3. Weekly review: ${hasCheck ? "last score " + u.history[u.history.length - 1].score + "/100" : "do your first one now with /review"}`,
    `${ps.length ? "✅" : "⏳"} 4. Your pack: ${ps.length ? ps.map((p) => PACK_NAMES[p].en).join(" + ") : left > 0 ? `free trial, ${left} day(s) left — /premium` : "choose it with /premium"}`,
    ``, `👉 Next step: ${!hasCheck ? "send /review (2 minutes)" : !ps.length ? "choose your pack with /premium" : "follow today's plan and log your weight on Sunday"}`,
    ``, `Questions? Just write them here 💬`,
  ] : [
    `🧭 TU GUÍA DAZ PERFORMANCE, ${u.name}`, ``,
    `✅ 1. Perfil configurado: ${SPLITS[u.split] ? SPLITS[u.split].es : u.split} · ${GOALS[u.goal] ? GOALS[u.goal].es : u.goal} · ${u.weight} kg`,
    `✅ 2. Telegram conectado: tu plan llega cada mañana`,
    `${hasCheck ? "✅" : "⏳"} 3. Revisión semanal: ${hasCheck ? "última puntuación " + u.history[u.history.length - 1].score + "/100" : "haz la primera ahora con /revision"}`,
    `${ps.length ? "✅" : "⏳"} 4. Tu pack: ${ps.length ? ps.map((p) => PACK_NAMES[p].es).join(" + ") : left > 0 ? `prueba gratis, te quedan ${left} día(s) — /premium` : "elígelo con /premium"}`,
    ``, `👉 Siguiente paso: ${!hasCheck ? "escribe /revision (2 minutos)" : !ps.length ? "elige tu pack con /premium" : "sigue el plan de hoy y apunta tu peso el domingo"}`,
    ``, `¿Dudas? Escríbelas aquí mismo 💬`,
  ];
  return lines.join("\n");
}

function helpText(L) {
  return L === "en"
    ? `🤖 DAZ PERFORMANCE · HELP\n\n/guide your personal guide\n/review weekly review (2 min)\n/weight 180 update your weight in lb (or /weight 82 kg)\n/plan your data\n/premium packs and payment\n/stop pause messages\n\n💬 Or just type your question and we'll answer.\n🌐 ${WEB}`
    : `🤖 DAZ PERFORMANCE · AYUDA\n\n/guia tu guía personal\n/revision revisión semanal (2 min)\n/peso 82.5 actualizar tu peso\n/plan tus datos\n/premium packs y pago\n/stop pausar envíos\n\n💬 O escribe tu pregunta y te respondemos.\n🌐 ${WEB}`;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.pathname === "/stripe" && request.method === "POST") return handleStripe(request, env);
    if (url.pathname.startsWith("/owner/")) return handleOwnerApi(request, env, url);

    // 1. GitHub Actions lee los clientes cada mañana (solo claves user_)
    if (url.pathname === "/subscribers" && request.method === "GET") {
      const auth = request.headers.get("Authorization");
      if (auth !== `Bearer ${env.ADMIN_SECRET}`) return new Response("Unauthorized", { status: 401 });
      const users = [];
      let cursor;
      do {
        const list = await env.DAZ_USERS.list({ prefix: "user_", cursor });
        for (const key of list.keys) {
          const val = await env.DAZ_USERS.get(key.name, "json");
          if (val && val.active) users.push(val);
        }
        cursor = list.list_complete ? null : list.cursor;
      } while (cursor);
      return new Response(JSON.stringify(users), { headers: { "Content-Type": "application/json" } });
    }

    // 2. Webhook de Telegram
    if (request.method === "POST") {
      let update;
      try { update = await request.json(); } catch (e) { return new Response("OK"); }
      if (update.callback_query) { await handleCallback(env, update.callback_query); return new Response("OK"); }
      const msg = update.message;
      if (!msg || !msg.text) return new Response("OK");
      if (String(msg.chat.id) === OWNER_ID) {
        const ot = msg.text.trim();
        if (ot === "/panel" || ot === "/estado" || ot === "/start") {
          await send(env, OWNER_ID, await ownerStatus(env));
          if (ot !== "/start") return new Response("OK");
        } else if (!ot.startsWith("/")) {
          await send(env, OWNER_ID, await ownerChat(env, ot));
          return new Response("OK");
        }
      }
      const chatId = msg.chat.id;
      const name = (msg.from && msg.from.first_name) || "Atleta";
      const text = msg.text.trim();
      const key = `user_${chatId}`;
      const saved = await env.DAZ_USERS.get(key, "json");
      const lang = saved ? saved.lang : ((msg.from && msg.from.language_code) || "es").startsWith("en") ? "en" : "es";

      if (text.startsWith("/start")) {
        const data = parseStart(text.split(" ")[1]);
        if (data) {
          const user = { ...(saved || {}), chat_id: chatId, name, ...data, active: true,
            created: saved && saved.created ? saved.created : new Date().toISOString(),
            updated: new Date().toISOString() };
          await env.DAZ_USERS.put(key, JSON.stringify(user));
          await send(env, chatId, summary(user));
        } else if (saved) {
          saved.active = true; saved.updated = new Date().toISOString();
          await env.DAZ_USERS.put(key, JSON.stringify(saved));
          await send(env, chatId, summary(saved));
        } else {
          await send(env, chatId, lang === "en"
            ? `👋 Welcome to DAZ Performance.\n\nTo get YOUR daily workout, set your weight, goal and training days here (1 minute):\n👉 ${PERFIL}\n\nThen tap "Activate on Telegram" and you're in.`
            : `👋 Bienvenido a DAZ Performance.\n\nPara recibir TU entrenamiento diario, pon tu peso, objetivo y días de entreno aquí (1 minuto):\n👉 ${PERFIL}\n\nLuego pulsa "Activar en Telegram" y listo.`);
        }
      } else if (String(chatId) === OWNER_ID && text.startsWith("/r ")) {
        const m = text.match(/^\/r\s+(-?\d+)\s+([\s\S]+)/);
        if (m) {
          const target = await env.DAZ_USERS.get(`user_${m[1]}`, "json");
          const tl = target && target.lang === "en" ? "en" : "es";
          await send(env, m[1], (tl === "en" ? "💬 DAZ Performance team:\n\n" : "💬 Equipo DAZ Performance:\n\n") + m[2]);
          await send(env, chatId, "✅ Enviado");
        }
      } else if (String(chatId) === OWNER_ID && text.startsWith("/setup")) {
        await tg(env, "setMyCommands", { commands: [
          { command: "guia", description: "Tu guía personal paso a paso" },
          { command: "revision", description: "Revisión semanal (peso, sueño, agua…)" },
          { command: "peso", description: "Actualizar tu peso: /peso 82.5" },
          { command: "plan", description: "Ver tus datos y tu pack" },
          { command: "premium", description: "Packs desde 1,99 €/mes" },
          { command: "ayuda", description: "Ayuda y preguntas" },
          { command: "stop", description: "Pausar envíos" },
        ] });
        await send(env, chatId, "✅ Menú de comandos actualizado");
      } else if (text.startsWith("/stop")) {
        if (saved) { saved.active = false; delete saved.checkin; await env.DAZ_USERS.put(key, JSON.stringify(saved)); }
        await sendClean(env, chatId, lang === "en"
          ? "⏸️ Daily messages paused. Send /start whenever you want to come back."
          : "⏸️ Envíos diarios pausados. Escribe /start cuando quieras volver.");
      } else if (text.startsWith("/plan")) {
        await send(env, chatId, saved ? summary(saved)
          : (lang === "en" ? `Set up your profile first: ${PERFIL}` : `Primero configura tu perfil: ${PERFIL}`));
      } else if (text.startsWith("/premium")) {
        await send(env, chatId, packsMenu(lang, chatId));
      } else if (!saved) {
        await send(env, chatId, lang === "en"
          ? `👋 Set up your profile first (1 minute): ${PERFIL}\n\nThen tap "Activate on Telegram".`
          : `👋 Primero configura tu perfil (1 minuto): ${PERFIL}\n\nLuego pulsa "Activar en Telegram".`);
      } else if (text.startsWith("/revision") || text.startsWith("/revisión") || text.startsWith("/review")) {
        saved.checkin = { step: 0, data: {} };
        await env.DAZ_USERS.put(key, JSON.stringify(saved));
        await sendClean(env, chatId, (lang === "en"
          ? "📋 WEEKLY REVIEW · 7 quick questions (2 minutes). With your answers we adjust your diet and training.\n\n"
          : "📋 REVISIÓN SEMANAL · 7 preguntas rápidas (2 minutos). Con tus respuestas ajustamos tu dieta y tu entrenamiento.\n\n") + CHECKIN[0][lang]);
      } else if (saved.checkin) {
        await checkinStep(env, saved, key, text);
      } else if (text.startsWith("/peso") || text.startsWith("/weight")) {
        const v = parseWeight(text.replace(/^\/(peso|weight)(@\w+)?/, ""), lang, saved.weight);
        if (v) {
          saved.weight = String(v); saved.updated = new Date().toISOString();
          await env.DAZ_USERS.put(key, JSON.stringify(saved));
          await send(env, chatId, lang === "en" ? `✅ Weight updated: ${weightText(v, "en")}. Your plan adapts from tomorrow.` : `✅ Peso actualizado: ${v} kg. Tu plan se adapta desde mañana.`);
        } else {
          await send(env, chatId, lang === "en" ? "Type it like this: /weight 180 (lb) or /weight 82 kg" : "Escríbelo así: /peso 82.5");
        }
      } else if (text.startsWith("/guia") || text.startsWith("/guía") || text.startsWith("/guide")) {
        await send(env, chatId, guide(saved, lang));
      } else if (text.startsWith("/ayuda") || text.startsWith("/help")) {
        await send(env, chatId, helpText(lang));
      } else if (text.startsWith("/")) {
        await send(env, chatId, helpText(lang));
      } else {
        const f = faqAnswer(text, lang);
        if (f) {
          await send(env, chatId, f[lang] + (lang === "en" ? "\n\nMore help: /help" : "\n\nMás ayuda: /ayuda"));
        } else {
          await send(env, chatId, lang === "en"
            ? "💬 Thanks! A person from the DAZ Performance team will answer you here within 24 h. Meanwhile, /guide shows your personal guide."
            : "💬 ¡Gracias! Una persona del equipo DAZ Performance te responde aquí en menos de 24 h. Mientras tanto, /guia te muestra tu guía personal.");
        }
        if (!f || f.fw) {
          await send(env, OWNER_ID, `❓ Pregunta de ${saved.name} (id ${chatId}):\n${text.slice(0, 800)}\n\nResponder: /r ${chatId} tu mensaje`);
        }
      }
      return new Response("OK");
    }

    return new Response("DAZ Performance Bot Worker Active");
  },
};
