#!/usr/bin/env python3
"""Envía al dueño por Telegram lo que se va a publicar hoy (DAZ Performance), con botones ✅ Sí / ❌ No.
1) Vía el asistente de Cloudflare (guarda el estado "pendiente").
2) Si el asistente no responde, lo envía directo por Telegram con los mismos botones."""
import datetime
import json
import os
import urllib.error
import urllib.parse
import urllib.request

WORKER = os.environ.get("CF_WORKER_URL", "").strip().rstrip("/")
SECRET = os.environ.get("ADMIN_SECRET", "").strip()
TOKEN = os.environ.get("TELEGRAM_TOKEN", "").strip()
OWNER = "5568511513"  # chat privado del dueño
RAW = "https://raw.githubusercontent.com/ivanjalda/DAZ-Premium-Fit-Performance/main/"


def post(url, data, headers=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (DAZ Performance Bot)", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read().decode()[:300]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]
    except Exception as e:  # noqa: BLE001
        return 0, str(e)[:300]


def main():
    hoy = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).date().isoformat()
    posts = json.load(open("social/posts.json", encoding="utf-8"))
    p = next((x for x in posts if x.get("date") == hoy), None) or (posts[-1] if posts else None)
    if not p:
        print("No hay publicación preparada")
        return
    d = p["date"]
    body = {"date": d, "caption": p.get("caption", ""), "image": RAW + f"social/img/{d}.jpg"}
    if os.path.exists(f"social/video/{d}.mp4"):
        body["video"] = RAW + f"social/video/{d}.mp4"

    if WORKER and SECRET:
        code, txt = post(WORKER + "/owner/approval", body, {"Authorization": f"Bearer {SECRET}"})
        print(f"Asistente: {code} {txt}")
        if code == 200:
            print("✅ Aprobación enviada al dueño")
            return
    else:
        print("Falta CF_WORKER_URL o ADMIN_SECRET")

    if not TOKEN:
        print("Falta TELEGRAM_TOKEN para el envío directo")
        return
    caption = (f"📲 PUBLICACIÓN DE HOY ({d}) · DAZ Performance\nFacebook + Instagram: foto, historia y vídeo\n\n"
               f"{body['caption'][:700]}\n\n¿La publico? Si no respondes, sale sola a las 21:00.")
    kb = {"inline_keyboard": [[{"text": "✅ Sí, publicar", "callback_data": f"pub_yes_{d}"},
                               {"text": "❌ No", "callback_data": f"pub_no_{d}"}]]}
    api = f"https://api.telegram.org/bot{TOKEN}/"
    code, txt = post(api + "sendPhoto", {"chat_id": OWNER, "photo": body["image"], "caption": caption[:1000], "reply_markup": kb})
    print(f"Telegram directo (foto): {code} {txt[:120]}")
    if code != 200:
        code, txt = post(api + "sendMessage", {"chat_id": OWNER, "text": caption, "reply_markup": kb})
        print(f"Telegram directo (texto): {code} {txt[:120]}")


if __name__ == "__main__":
    main()
