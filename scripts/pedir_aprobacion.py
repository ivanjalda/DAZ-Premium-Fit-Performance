#!/usr/bin/env python3
"""Envía al dueño por Telegram lo que se va a publicar hoy, con botones ✅ Sí / ❌ No."""
import datetime
import json
import os
import urllib.request

WORKER = os.environ.get("CF_WORKER_URL", "").rstrip("/")
SECRET = os.environ.get("ADMIN_SECRET", "")
RAW = "https://raw.githubusercontent.com/ivanjalda/DAZ-Premium-Fit-Performance/main/"


def main():
    if not (WORKER and SECRET):
        print("Sin CF_WORKER_URL / ADMIN_SECRET")
        return
    hoy = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).date().isoformat()
    posts = json.load(open("social/posts.json", encoding="utf-8"))
    p = next((x for x in posts if x.get("date") == hoy), None) or (posts[-1] if posts else None)
    if not p:
        return
    d = p["date"]
    body = {"date": d, "caption": p.get("caption", ""), "image": RAW + f"social/img/{d}.jpg"}
    if os.path.exists(f"social/video/{d}.mp4"):
        body["video"] = RAW + f"social/video/{d}.mp4"
    req = urllib.request.Request(WORKER + "/owner/approval", data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {SECRET}", "Content-Type": "application/json"})
    print(urllib.request.urlopen(req, timeout=60).read().decode()[:200])


if __name__ == "__main__":
    main()
