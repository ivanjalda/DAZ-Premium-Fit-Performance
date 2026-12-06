#!/usr/bin/env python3
"""Revisa la publicación de hoy de DAZ Performance y avisa al dueño por Telegram.

Cómo funciona ahora (publicación automática con 2 horas para pararla):
1) Revisión automática (scripts/revision_redes.py).
2) Si algo falla: NO se publica y llega un mensaje corto con el motivo.
3) Si todo está bien: llega la vista previa con un solo botón "🚫 No publicar".
   Si nadie lo pulsa en 2 horas, sale sola en Facebook e Instagram (lo hace meta_publisher.py).
   Si lo pulsas, se cancela para siempre.

El estado de cada publicación se guarda en social/cola.json.
"""
import datetime
import json
import os
import urllib.error
import urllib.request

from revision_redes import revisar

TOKEN = os.environ.get("TELEGRAM_TOKEN", "").strip()
# Chat del dueño: se toma del secreto TELEGRAM_CHAT_ID (como antes en meta_publisher.py).
# Solo si el secreto no llega se usa el chat privado conocido, para no perder el aviso.
OWNER = os.environ.get("TELEGRAM_CHAT_ID", "").strip() or "5568511513"
RAW = "https://raw.githubusercontent.com/ivanjalda/DAZ-Premium-Fit-Performance/main/"
SITE = "https://dazperformance.com/"
POSTS = "social/posts.json"
COLA = "social/cola.json"
VENTANA = datetime.timedelta(hours=2)  # tiempo para pulsar "🚫 No publicar"
try:
    from zoneinfo import ZoneInfo
    ZONA_ES = ZoneInfo("Europe/Madrid")
except Exception:  # noqa: BLE001
    ZONA_ES = datetime.timezone(datetime.timedelta(hours=1))


def ahora_utc():
    return datetime.datetime.now(datetime.timezone.utc)


def post(url, data, headers=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (DAZ Performance Bot)", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]
    except Exception as e:  # noqa: BLE001
        return 0, str(e)[:300]


def telegram(metodo, datos):
    """Llama al bot de Telegram. Devuelve el resultado o None si no se pudo."""
    if not TOKEN:
        print("Falta TELEGRAM_TOKEN")
        return None
    code, txt = post(f"https://api.telegram.org/bot{TOKEN}/{metodo}", datos)
    if code != 200:
        print(f"Telegram {metodo}: {code} {txt[:150]}")
        return None
    try:
        return json.loads(txt).get("result")
    except json.JSONDecodeError:
        return None


def cargar(path, vacio):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return vacio


def guardar_cola(cola):
    keep = sorted(cola)[-30:]
    json.dump({k: cola[k] for k in keep}, open(COLA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def foto_publica(url):
    """Telegram necesita la foto en internet: se usa la copia de GitHub, que está lista nada más guardarse."""
    return RAW + url[len(SITE):] if url.startswith(SITE) else url


def avisar_rechazo(fecha, motivos):
    texto = f"⚠️ La publicación del {fecha} no sale en redes.\nMotivo: {'; '.join(motivos)}."
    return telegram("sendMessage", {"chat_id": OWNER, "text": texto[:900]}) is not None


def enviar_vista_previa(p, ahora):
    """Manda la foto con el texto y el botón 🚫 No publicar. Devuelve el mensaje enviado o None."""
    d = p["date"]
    hora = (ahora + VENTANA).astimezone(ZONA_ES).strftime("%H:%M")
    caption = (f"📲 Publicación del {d} · DAZ Performance\nFacebook + Instagram\n\n{p.get('caption', '')[:650]}\n\n"
               f"✅ Revisada. Sale sola a partir de las {hora} (hora de España).\nSi no la quieres, pulsa 🚫 No publicar.")
    # "pub_no_FECHA" es el botón que el bot de Telegram ya entiende para cancelar
    kb = {"inline_keyboard": [[{"text": "🚫 No publicar", "callback_data": f"pub_no_{d}"}]]}
    msg = telegram("sendPhoto", {"chat_id": OWNER, "photo": foto_publica(p["image"]), "caption": caption[:1000], "reply_markup": kb})
    if not msg:
        msg = telegram("sendMessage", {"chat_id": OWNER, "text": caption, "reply_markup": kb})
    return msg


def preparar(p, posts, cola, ahora=None, comprobar_web=True):
    """Revisa una publicación y avisa. Devuelve el estado guardado en la cola."""
    ahora = ahora or ahora_utc()
    d = p["date"]
    entrada = cola.get(d, {})
    if entrada.get("estado") in ("en_espera", "publicada", "cancelada", "rechazada"):
        return entrada
    motivos = revisar(p, posts, comprobar_web=comprobar_web, ahora=ahora)
    if motivos:
        entrada = {"estado": "rechazada", "motivos": motivos, "revisada": ahora.isoformat()}
        entrada["aviso_enviado"] = avisar_rechazo(d, motivos)
        print(f"❌ {d} no pasa la revisión: {'; '.join(motivos)}")
    else:
        msg = enviar_vista_previa(p, ahora)
        if msg:
            entrada = {"estado": "en_espera", "revisada": ahora.isoformat(),
                       "publicar_desde": (ahora + VENTANA).isoformat(),
                       "mensaje": {"chat_id": msg.get("chat", {}).get("id", OWNER), "message_id": msg.get("message_id"),
                                   "foto": "photo" in msg}}
            print(f"✅ {d} revisada: vista previa enviada, sale sola a partir de {entrada['publicar_desde']}")
        else:
            # Sin aviso no empieza la cuenta atrás: se vuelve a intentar en la próxima ronda
            entrada = {"estado": "sin_aviso", "revisada": ahora.isoformat()}
            print(f"⏳ {d} revisada, pero el aviso por Telegram no salió; se reintenta más tarde")
    cola[d] = entrada
    return entrada


def main():
    posts = cargar(POSTS, [])
    hoy = ahora_utc().date().isoformat()
    p = next((x for x in posts if x.get("date") == hoy), None)
    if not p:
        print("No hay publicación preparada para hoy")
        return
    cola = cargar(COLA, {})
    preparar(p, posts, cola)
    guardar_cola(cola)


if __name__ == "__main__":
    main()
