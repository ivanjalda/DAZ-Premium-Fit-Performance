"""Publica solo, cada día, en Facebook e Instagram de DAZ Performance (API oficial de Meta, gratis).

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

API = "https://graph.facebook.com/v21.0"
TOKEN = os.environ.get("META_TOKEN", "").strip()
PAGE = os.environ.get("FB_PAGE_ID", "").strip() or "1521333467721963"  # página DAZ Performance
IG = os.environ.get("IG_USER_ID", "").strip()
TG_TOKEN = os.environ.get("TELEGRAM_TOKEN", "").strip()
OWNER = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
FOTOS_DESDE = os.environ.get("FOTOS_DESDE", "2026-12-14")
STATE = "social/published.json"
WORKER = os.environ.get("CF_WORKER_URL", "").rstrip("/")
ADMIN = os.environ.get("ADMIN_SECRET", "")
ULTIMA_HORA_UTC = 20  # si el dueño no responde, se publica a partir de las 21:00 (hora de España)


def aprobacion(date):
    """Lo que ha dicho el dueño por Telegram: yes / no / pending / none."""
    if not (WORKER and ADMIN):
        return "yes"
    try:
        req = urllib.request.Request(f"{WORKER}/owner/approval?date={date}",
                                     headers={"Authorization": f"Bearer {ADMIN}", **UA})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode()).get("status", "none")
    except Exception:
        return "yes"
UA = {"User-Agent": "Mozilla/5.0 (DAZ Social Bot)"}
done, errors = [], []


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
    call(f"{IG}/media_publish", {"creation_id": c})
    done.append(label)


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


def main():
    if not TOKEN:
        print("[META] Sin llave todavía: no se publica nada.")
        return
    prepare()
    if not IG:
        print("[META] No se encontró la cuenta de Instagram de la página.")
    posts = json.load(open("social/posts.json", encoding="utf-8"))
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    p = next((x for x in posts if x.get("date") == today), None)
    if not p:
        print("[META] Aún no hay publicación de hoy.")
        return
    if not reachable(p["image"]):
        print("[META] La imagen de hoy todavía no está en la web; se reintenta más tarde.")
        return
    decision = aprobacion(today)
    hora = datetime.datetime.now(datetime.timezone.utc).hour
    if decision == "no":
        print("[META] El dueño ha dicho que hoy no se publique.")
        return
    if decision in ("pending", "none") and hora < ULTIMA_HORA_UTC:
        print("[META] Esperando el sí del dueño por Telegram.")
        return
    state_all = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    st = state_all.setdefault(today, {})
    cap = p["caption"].replace(" · https://dazperformance.com/premium.html", "\n👉 Enlace en la bio: dazperformance.com")
    video = p.get("video") or ""
    if video and reachable(video):
        step(st, "ig_reel", lambda: ig_publish({"media_type": "REELS", "video_url": video, "caption": cap,
                                                "share_to_feed": "true"}, "Reel en Instagram", wait=True))
        step(st, "fb_reel", lambda: (call(f"{PAGE}/videos", {"file_url": video, "description": p["caption"]}),
                                     done.append("Vídeo en Facebook")))
    if p.get("image_story") and reachable(p["image_story"]):
        step(st, "ig_story", lambda: ig_publish({"media_type": "STORIES", "image_url": p["image_story"]},
                                                "Historia en Instagram"))
    if today >= FOTOS_DESDE:
        step(st, "ig_photo", lambda: ig_publish({"image_url": p["image"], "caption": cap}, "Foto en Instagram"))
        step(st, "fb_photo", lambda: (call(f"{PAGE}/photos", {"url": p["image"], "caption": p["caption"]}),
                                      done.append("Foto en Facebook")))
    keep = sorted(state_all)[-30:]
    json.dump({k: state_all[k] for k in keep}, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    msg = ["📲 Redes DAZ Performance"] + [f"✅ {d}" for d in done] + [f"⚠️ {e}" for e in errors]
    print("\n".join(msg))
    if (done or errors) and TG_TOKEN and OWNER:
        data = urllib.parse.urlencode({"chat_id": OWNER, "text": "\n".join(msg)[:3900]}).encode()
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
                                                          data=data, headers=UA), timeout=20)
        except Exception:
            pass


if __name__ == "__main__":
    main()
