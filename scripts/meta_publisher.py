"""Publica solo en Facebook e Instagram de DAZ Performance (API oficial de Meta, gratis).

Cómo decide qué publicar (social/cola.json):
- Cada publicación ya pasó la revisión automática y el dueño recibió la vista previa con el botón "🚫 No publicar".
- Si han pasado 2 horas y nadie pulsó "🚫 No publicar", se publica sola.
- Si el dueño la paró (botón o escribiendo "no publiques hoy"), queda cancelada para siempre.
- Si el dueño escribe "publica", sale ya, sin esperar las 2 horas.
- Antes de publicar se repite la revisión; si algo falla, no se publica y se avisa con el motivo.
- Al terminar llega por Telegram un solo mensaje con los enlaces de lo publicado.

Publica el contenido que crea social_daily.py:
- Reel (vídeo vertical) en Instagram y en Facebook.
- Historia en Instagram.
- Foto del día en Instagram y Facebook (desde la fecha indicada en FOTOS_DESDE, para no repetir
  las publicaciones que ya estaban programadas a mano).
No hace nada si faltan las claves (META_TOKEN, FB_PAGE_ID, IG_USER_ID). Nunca publica dos veces lo mismo.
"""
import datetime
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

import pedir_aprobacion as aviso
from revision_redes import caption_instagram, revisar

API = "https://graph.facebook.com/v21.0"
TOKEN = os.environ.get("META_TOKEN", "").strip()
PAGE = os.environ.get("FB_PAGE_ID", "").strip() or "1521333467721963"  # página DAZ Performance
IG = os.environ.get("IG_USER_ID", "").strip()
FOTOS_DESDE = os.environ.get("FOTOS_DESDE", "2026-12-14")
STATE = "social/published.json"
WORKER = os.environ.get("CF_WORKER_URL", "").rstrip("/")
ADMIN = os.environ.get("ADMIN_SECRET", "")
DIAS_MAX = 3          # solo se publican cosas de los últimos 3 días (nada viejo)
MAX_MENSAJES = 10     # como mucho 10 mensajes de Telegram por ronda
INTENTOS_MAX = 3      # si una red falla 3 veces seguidas, se deja de intentar y se avisa
UA = {"User-Agent": "Mozilla/5.0 (DAZ Social Bot)"}
done, errors, links = [], [], []  # lo publicado, los fallos y los enlaces de esta ronda


def veto(date):
    """Lo que ha dicho el dueño por Telegram: "no" = parada, "yes" = publicar ya, "none"/"pending" = nada.
    None = no se ha podido saber (entonces se espera, para no publicar algo que quizá paró)."""
    if not (WORKER and ADMIN):
        print("[META] Falta CF_WORKER_URL o ADMIN_SECRET: no se puede saber si el dueño la paró.")
        return None
    try:
        req = urllib.request.Request(f"{WORKER}/owner/approval?date={date}",
                                     headers={"Authorization": f"Bearer {ADMIN}", **UA})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode()).get("status", "none")
    except Exception as e:  # noqa: BLE001
        print(f"[META] No se pudo leer el botón del dueño: {e}")
        return None


def call(path, params, method="POST"):
    params = {**params, "access_token": TOKEN}
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode(), headers=UA)
    else:
        req = urllib.request.Request(url, data=data, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="ignore")
        try:
            msg = json.loads(body).get("error", {}).get("message", body)
        except json.JSONDecodeError:
            msg = body
        raise RuntimeError(msg[:200])


def reachable(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers=UA), timeout=30) as r:
            return r.status == 200
    except Exception:
        return False


def permalink(media_id, defecto):
    try:
        return call(media_id, {"fields": "permalink"}, "GET").get("permalink") or defecto
    except Exception:
        return defecto


def ig_publish(params, label, wait=False):
    if not IG:
        raise RuntimeError("sin cuenta de Instagram")
    c = call(f"{IG}/media", params)["id"]
    if wait:
        for _ in range(40):
            st = call(c, {"fields": "status_code"}, "GET").get("status_code")
            if st == "FINISHED":
                break
            if st == "ERROR":
                raise RuntimeError("Instagram no pudo procesar el vídeo")
            time.sleep(15)
    media = call(f"{IG}/media_publish", {"creation_id": c}).get("id", "")
    done.append(label)
    if media and params.get("media_type") != "STORIES":
        links.append(f"{label}: {permalink(media, 'https://www.instagram.com/')}")


def fb_publish(path, params, label):
    r = call(f"{PAGE}/{path}", params)
    done.append(label)
    pid = r.get("post_id") or r.get("id")
    if pid:
        links.append(f"{label}: https://www.facebook.com/{pid}")


def step(state, key, fn):
    if state.get(key):
        return
    try:
        fn()
        state[key] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    except Exception as e:
        errors.append(f"{key}: {e}")


def prepare():
    """Con la llave del usuario del sistema, saca la llave de la página y la cuenta de Instagram."""
    global TOKEN, IG
    try:
        info = call(PAGE, {"fields": "access_token,instagram_business_account"}, "GET")
    except Exception as e:
        print(f"[META] No se pudo leer la página: {e}")
        return
    if info.get("access_token"):
        TOKEN = info["access_token"]
    if not IG and info.get("instagram_business_account"):
        IG = info["instagram_business_account"]["id"]


def cambiar_vista_previa(entrada, texto):
    """Cambia el mensaje de la vista previa (quita el botón) para que se vea si salió o se canceló."""
    m = entrada.get("mensaje") or {}
    if not m.get("message_id"):
        return
    base = {"chat_id": m.get("chat_id") or aviso.OWNER, "message_id": m["message_id"], "reply_markup": {"inline_keyboard": []}}
    if m.get("foto", True):
        aviso.telegram("editMessageCaption", {**base, "caption": texto})
    else:
        aviso.telegram("editMessageText", {**base, "text": texto})


def publicar(p, state_all):
    """Publica una publicación en las redes. Devuelve (lo publicado, fallos)."""
    d = p["date"]
    st = state_all.setdefault(d, {})
    antes_done, antes_err = len(done), len(errors)
    cap = caption_instagram(p)
    video = p.get("video") or ""
    if video and reachable(video):
        step(st, "ig_reel", lambda: ig_publish({"media_type": "REELS", "video_url": video, "caption": cap,
                                                "share_to_feed": "true"}, "Reel en Instagram", wait=True))
        step(st, "fb_reel", lambda: fb_publish("videos", {"file_url": video, "description": p["caption"]}, "Vídeo en Facebook"))
    if p.get("image_story") and reachable(p["image_story"]):
        step(st, "ig_story", lambda: ig_publish({"media_type": "STORIES", "image_url": p["image_story"]},
                                                "Historia en Instagram"))
    if d >= FOTOS_DESDE:
        step(st, "ig_photo", lambda: ig_publish({"image_url": p["image"], "caption": cap}, "Foto en Instagram"))
        step(st, "fb_photo", lambda: fb_publish("photos", {"url": p["image"], "caption": p["caption"]}, "Foto en Facebook"))
    return done[antes_done:], errors[antes_err:]


def main(ahora=None):
    ahora = ahora or aviso.ahora_utc()
    done.clear(); errors.clear(); links.clear()
    if not TOKEN:
        print("[META] Sin llave todavía: no se publica nada.")
        return
    prepare()
    if not IG:
        print("[META] No se encontró la cuenta de Instagram de la página.")
    posts = aviso.cargar(aviso.POSTS, [])
    cola = aviso.cargar(aviso.COLA, {})
    state_all = aviso.cargar(STATE, {})
    por_fecha = {p.get("date"): p for p in posts}
    hoy = ahora.date().isoformat()
    limite = (ahora.date() - datetime.timedelta(days=DIAS_MAX)).isoformat()
    mensajes = []  # se mandan juntos al final

    # 1. Si la de hoy aún no se revisó o el aviso no llegó, se hace ahora
    for d, p in por_fecha.items():
        e = cola.get(d, {})
        if (d == hoy and not e) or (e.get("estado") == "sin_aviso" and d >= limite):
            if reachable(p.get("image", "")):
                aviso.preparar(p, posts, cola, ahora)

    # 2. Publicar lo que ya cumplió las 2 horas sin "🚫 No publicar"
    publicadas = []
    for d in sorted(cola):
        e = cola[d]
        if e.get("estado") != "en_espera":
            continue
        p = por_fecha.get(d)
        if d < limite or not p:
            e["estado"] = "caducada"
            continue
        decision = veto(d)
        if decision == "no":
            e.update(estado="cancelada", cancelada=ahora.isoformat())
            cambiar_vista_previa(e, f"🚫 Cancelada · la publicación del {d} no saldrá.")
            print(f"[META] {d}: cancelada por el dueño.")
            continue
        if decision is None:
            if not e.get("aviso_boton"):
                e["aviso_boton"] = True
                mensajes.append(f"⚠️ {d}: no puedo comprobar el botón 🚫 No publicar, así que espero. Lo vuelvo a mirar cada hora.")
            continue
        desde = datetime.datetime.fromisoformat(e.get("publicar_desde", ahora.isoformat()))
        if decision != "yes" and ahora < desde:
            print(f"[META] {d}: sale sola a partir de {desde.isoformat()} si no la paras.")
            continue
        if not reachable(p["image"]):
            print(f"[META] {d}: la imagen todavía no está en la web; se reintenta más tarde.")
            continue
        motivos = revisar(p, posts, comprobar_web=False, ahora=ahora)
        if motivos:
            e.update(estado="rechazada", motivos=motivos)
            cambiar_vista_previa(e, f"⚠️ La publicación del {d} no sale: {'; '.join(motivos)}.")
            mensajes.append(f"⚠️ La publicación del {d} no sale.\nMotivo: {'; '.join(motivos)}.")
            continue
        hechas, fallos = publicar(p, state_all)
        e["intentos"] = e.get("intentos", 0) + 1
        if not fallos:
            e.update(estado="publicada", publicada=ahora.isoformat())
            cambiar_vista_previa(e, f"✅ Publicada · {d} · DAZ Performance")
            publicadas.append(d)
        elif e["intentos"] >= INTENTOS_MAX:
            e.update(estado="con_fallos", fallos=fallos)
            mensajes.append(f"⚠️ {d}: no se pudo publicar en todas las redes tras {INTENTOS_MAX} intentos.\n" + "\n".join(fallos))
        else:
            mensajes.append(f"⚠️ {d}: fallo al publicar (se reintenta en la próxima hora):\n" + "\n".join(fallos))

    keep = sorted(state_all)[-30:]
    json.dump({k: state_all[k] for k in keep}, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    aviso.guardar_cola(cola)

    if done or links:
        mensajes.insert(0, "\n".join([f"📲 Publicado en redes · DAZ Performance {' · '.join(publicadas)}".strip()] + [f"✅ {x}" for x in done]
                                     + ([""] + [f"🔗 {x}" for x in links] if links else [])))
    for texto in mensajes[:MAX_MENSAJES]:
        print(texto)
        aviso.telegram("sendMessage", {"chat_id": aviso.OWNER, "text": texto[:3900], "disable_web_page_preview": True})
    if not mensajes:
        print("[META] Nada nuevo que publicar en esta ronda.")


if __name__ == "__main__":
    main()
