"""Construye la biblioteca completa de ejercicios (todos los ejercicios de cada músculo) en español.

- Fuente: Free Exercise DB (dominio público, 800+ ejercicios con imágenes de técnica).
- Nombres en español con un traductor propio; si existe GEMINI_API_KEY, el motor traduce también
  los pasos de técnica poco a poco cada día (se guardan y no se repiten).
- Guarda data/ejercicios.json para la página ejercicios.html e imágenes reducidas en assets/ejercicios/.
"""
import io
import json
import os
import re
import time
import urllib.request

DB = "https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/dist/exercises.json"
IMG = "https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/{id}/{n}.jpg"
OUT_IMG = "assets/ejercicios"
CACHE = "data/ejercicios_es.json"
OUT = "data/ejercicios.json"
GEMINI = os.environ.get("GEMINI_API_KEY", "").strip()
UA = {"User-Agent": "DAZ Performance"}

MUSC = {"chest": "pecho", "lats": "espalda", "middle back": "espalda", "lower back": "lumbar", "shoulders": "hombro",
        "traps": "trapecio", "biceps": "biceps", "triceps": "triceps", "forearms": "antebrazo", "quadriceps": "cuadriceps",
        "hamstrings": "femoral", "glutes": "gluteo", "calves": "gemelo", "abdominals": "abdomen", "adductors": "aductores",
        "abductors": "abductores", "neck": "cuello"}
MUSC_ES = {"chest": "pectoral", "lats": "dorsal", "middle back": "espalda media", "lower back": "lumbar", "shoulders": "hombro",
           "traps": "trapecio", "biceps": "bíceps", "triceps": "tríceps", "forearms": "antebrazo", "quadriceps": "cuádriceps",
           "hamstrings": "femoral", "glutes": "glúteo", "calves": "gemelo", "abdominals": "abdomen", "adductors": "aductores",
           "abductors": "abductores", "neck": "cuello"}
EQUIP = {"barbell": "barra", "dumbbell": "mancuernas", "cable": "polea", "machine": "máquina", "body only": "peso corporal",
         "kettlebells": "kettlebell", "bands": "bandas", "e-z curl bar": "barra Z", "medicine ball": "balón medicinal",
         "exercise ball": "fitball", "foam roll": "rodillo", "other": "otro", None: "sin material"}
LEVEL = {"beginner": "principiante", "intermediate": "intermedio", "expert": "avanzado"}

# Frases (de más larga a más corta) -> español. El material se añade al final como "con ...".
PHRASES = [
    ("arnold press", "press Arnold"), ("triceps pushdown", "extensión de tríceps en polea"), ("rope attachment", "con cuerda"), ("ab crunch", "crunch abdominal"),
    ("back flyes", "pájaro"), ("arnold dumbbell press", "press Arnold"), ("against an incline", "apoyado en banco inclinado"),
    ("flat bench", "en banco plano"), ("hanging", "colgado"), ("shoulder military press", "press militar"),
    ("romanian deadlift", "peso muerto rumano"), ("stiff-legged deadlift", "peso muerto piernas rígidas"),
    ("stiff legged deadlift", "peso muerto piernas rígidas"), ("sumo deadlift", "peso muerto sumo"), ("deadlift", "peso muerto"),
    ("bench press", "press de banca"), ("floor press", "press en el suelo"), ("military press", "press militar"),
    ("shoulder press", "press de hombro"), ("overhead press", "press por encima de la cabeza"), ("arnold", "Arnold"),
    ("chest press", "press de pecho"), ("leg press", "prensa de piernas"), ("hack squat", "sentadilla hack"),
    ("front squat", "sentadilla frontal"), ("full squat", "sentadilla completa"), ("split squat", "sentadilla búlgara"),
    ("goblet squat", "sentadilla goblet"), ("box squat", "sentadilla al cajón"), ("squats", "sentadillas"), ("squat", "sentadilla"),
    ("lat pulldown", "jalón al pecho"), ("pulldown", "jalón"), ("pull-ups", "dominadas"), ("pull-up", "dominada"),
    ("pullups", "dominadas"), ("chin-up", "dominada supina"), ("chin up", "dominada supina"), ("push-ups", "flexiones"),
    ("push-up", "flexión"), ("pushups", "flexiones"), ("pushdown", "extensión en polea"), ("pullover", "pullover"),
    ("leg extensions", "extensión de cuádriceps"), ("leg extension", "extensión de cuádriceps"),
    ("leg curls", "curl femoral"), ("leg curl", "curl femoral"), ("calf raises", "elevación de gemelos"),
    ("calf raise", "elevación de gemelos"), ("calf press", "prensa de gemelos"), ("hip thrust", "hip thrust"),
    ("glute bridge", "puente de glúteo"), ("glute kickback", "patada de glúteo"), ("good morning", "buenos días"),
    ("lateral raise", "elevación lateral"), ("side lateral raise", "elevación lateral"), ("front raise", "elevación frontal"),
    ("rear delt raise", "elevación de deltoides posterior"), ("rear delt row", "remo de deltoides posterior"),
    ("reverse flyes", "pájaro"), ("reverse fly", "pájaro"), ("face pull", "face pull"), ("upright row", "remo al cuello"),
    ("bent over", "inclinado"), ("one-arm", "a una mano"), ("one arm", "a una mano"), ("single-arm", "a una mano"),
    ("single-leg", "a una pierna"), ("one-leg", "a una pierna"), ("close-grip", "agarre cerrado"), ("wide-grip", "agarre ancho"),
    ("medium grip", "agarre medio"), ("reverse grip", "agarre invertido"), ("neutral grip", "agarre neutro"),
    ("hammer curls", "curl martillo"), ("hammer curl", "curl martillo"), ("preacher curl", "curl Scott"),
    ("concentration curls", "curl concentrado"), ("concentration curl", "curl concentrado"), ("skullcrusher", "press francés"),
    ("skull crusher", "press francés"), ("triceps extension", "extensión de tríceps"), ("tricep extension", "extensión de tríceps"),
    ("kickback", "patada"), ("crossover", "cruce"), ("flyes", "aperturas"), ("flye", "apertura"), ("fly", "apertura"),
    ("shrugs", "encogimientos"), ("shrug", "encogimiento"), ("crunches", "encogimientos abdominales"), ("crunch", "crunch"),
    ("sit-up", "abdominal"), ("leg raise", "elevación de piernas"), ("knee raise", "elevación de rodillas"),
    ("russian twist", "giro ruso"), ("plank", "plancha"), ("hyperextension", "hiperextensión"), ("lunges", "zancadas"),
    ("lunge", "zancada"), ("step-up", "subida al cajón"), ("step up", "subida al cajón"), ("dips", "fondos"), ("dip", "fondo"),
    ("rows", "remos"), ("row", "remo"), ("curls", "curl"), ("curl", "curl"), ("press", "press"), ("raises", "elevaciones"),
    ("raise", "elevación"), ("extension", "extensión"), ("rollout", "rueda abdominal"), ("clean", "cargada"), ("snatch", "arrancada"),
    ("jerk", "envión"), ("windmill", "molino"), ("swing", "balanceo"), ("twist", "giro"), ("bridge", "puente"),
    ("incline", "inclinado"), ("decline", "declinado"), ("seated", "sentado"), ("standing", "de pie"), ("lying", "tumbado"),
    ("kneeling", "de rodillas"), ("alternating", "alterno"), ("alternate", "alterno"), ("reverse", "invertido"),
    ("weighted", "con lastre"), ("assisted", "asistido"), ("isometric", "isométrico"), ("behind the head", "tras nuca"),
    ("behind the neck", "tras nuca"), ("overhead", "por encima de la cabeza"), ("triceps", "tríceps"), ("tricep", "tríceps"),
    ("biceps", "bíceps"), ("bicep", "bíceps"), ("chest", "pecho"), ("shoulder", "hombro"), ("calf", "gemelo"), ("glute", "glúteo"),
    ("hip", "cadera"), ("leg", "pierna"), ("arm", "brazo"), ("wrist", "muñeca"), ("neck", "cuello"), ("back", "espalda"),
    ("oblique", "oblicuo"), ("side", "lateral"), ("high", "alta"), ("low", "baja"), ("wide", "ancho"), ("narrow stance", "pies juntos"),
    ("wide stance", "pies separados"), ("on knees", "de rodillas"), ("on the floor", "en el suelo"), ("rope", "cuerda"),
]
EQUIP_WORDS = [("smith machine", "en máquina Smith"), ("barbell", "con barra"), ("dumbbells", "con mancuernas"),
               ("dumbbell", "con mancuerna"), ("kettlebells", "con kettlebell"), ("kettlebell", "con kettlebell"),
               ("cable", "en polea"), ("machine", "en máquina"), ("leverage", "en máquina"), ("band", "con banda"),
               ("bands", "con bandas"), ("ez-bar", "con barra Z"), ("ez bar", "con barra Z"), ("e-z bar", "con barra Z"),
               ("plate", "con disco"), ("medicine ball", "con balón medicinal"), ("exercise ball", "en fitball"),
               ("bodyweight", "con peso corporal"), ("smith", "en máquina Smith")]
DROP = {"with", "the", "a", "an", "on", "to", "of", "and", "-", "attachment", "version", "medium", "grip", "in", "at", "from"}


def name_es(name: str) -> str:
    low = " " + re.sub(r"[()]", " ", name.lower()).replace(" - ", " ") + " "
    low = low.replace(" shoulder military press ", " military press ").replace(" shoulder  military  press ", " military press ")
    suffix = []
    for en, es in EQUIP_WORDS:
        if f" {en} " in low:
            low = low.replace(f" {en} ", " ")
            if es not in suffix and not any(es.split()[-1] in s for s in suffix):
                suffix.append(es)
    out = []
    i = 0
    words = low.split()
    while i < len(words):
        matched = False
        for n in (4, 3, 2, 1):
            chunk = " ".join(words[i:i + n])
            hit = next((es for en, es in PHRASES if en == chunk), None)
            if hit:
                out.append(hit)
                i += n
                matched = True
                break
        if not matched:
            w = words[i]
            if w not in DROP and not w.isdigit():
                out.append(w)
            i += 1
    # Reordenar: el ejercicio principal primero, luego modificadores (inclinado, sentado...)
    mods = {"inclinado", "declinado", "sentado", "de pie", "tumbado", "de rodillas", "alterno", "invertido", "a una mano",
            "a una pierna", "agarre cerrado", "agarre ancho", "agarre medio", "agarre invertido", "agarre neutro", "con lastre",
            "asistido", "isométrico", "tras nuca", "pies juntos", "pies separados", "colgado", "en banco plano",
            "con cuerda", "apoyado en banco inclinado"}
    core = [w for w in out if w not in mods]
    mod = [w for w in out if w in mods]
    txt = " ".join(core + mod + suffix).strip()
    txt = re.sub(r"\s+", " ", txt)
    return (txt[:1].upper() + txt[1:]) if txt else name


# Modelos de Gemini en orden (Google retira modelos para cuentas nuevas: 404). GEMINI_MODELS los cambia.
MODELOS_GEMINI = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite", "gemini-flash-lite-latest", "gemini-flash-latest"]


def gemini_translate(batch):
    prompt = ("Traduce al español de España, con lenguaje claro de entrenador personal, estos ejercicios de gimnasio. "
              "Devuelve SOLO JSON: lista de objetos {id, nombre, pasos} (pasos = lista de frases cortas). Datos:\n" +
              json.dumps([{"id": e["id"], "name": e["name"], "steps": e["instructions"]} for e in batch], ensure_ascii=False))
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}).encode()
    ultimo = None
    for modelo in list(dict.fromkeys([m.strip() for m in os.environ.get("GEMINI_MODELS", "").split(",") if m.strip()] + MODELOS_GEMINI)):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={GEMINI}"
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}), timeout=120)
        except urllib.error.HTTPError as ex:
            if ex.code in (400, 403, 404, 429, 500, 503):
                ultimo = ex
                continue  # modelo retirado, sin cuota u ocupado: el siguiente
            raise
        txt = json.loads(r.read().decode())["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(txt)
    raise ultimo or RuntimeError("Gemini sin modelos")


def main():
    db = json.loads(urllib.request.urlopen(urllib.request.Request(DB, headers=UA), timeout=60).read().decode())
    db = [e for e in db if e.get("category") in ("strength", "powerlifting", "olympic weightlifting", "plyometrics", "stretching")
          and e.get("images")]
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    # Traducción completa con Gemini (si hay clave), por tandas para no pasar el límite gratuito
    if GEMINI:
        todo = [e for e in db if e["id"] not in cache]
        for k in range(0, min(len(todo), 200), 20):
            try:
                for t in gemini_translate(todo[k:k + 20]):
                    if t.get("id") and t.get("nombre"):
                        cache[t["id"]] = {"nombre": t["nombre"], "pasos": t.get("pasos") or []}
                time.sleep(5)
            except Exception as e:
                print("[EJ] Traducción pendiente:", e)
                break
        os.makedirs("data", exist_ok=True)
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    os.makedirs(OUT_IMG, exist_ok=True)
    try:
        from PIL import Image
    except ImportError:
        Image = None
    items, new_img = [], 0
    for e in db:
        prim = e.get("primaryMuscles") or []
        group = MUSC.get(prim[0], "otros") if prim else "otros"
        tr = cache.get(e["id"], {})
        items.append({
            "id": e["id"], "n": tr.get("nombre") or name_es(e["name"]), "en": e["name"], "g": group,
            "cat": "estiramiento" if e["category"] == "stretching" else ("pliometría" if e["category"] == "plyometrics" else "fuerza"),
            "m": [MUSC_ES.get(x, x) for x in prim], "s": [MUSC_ES.get(x, x) for x in (e.get("secondaryMuscles") or [])],
            "eq": EQUIP.get(e.get("equipment"), e.get("equipment") or ""), "lv": LEVEL.get(e.get("level"), ""),
            "t": "compuesto" if e.get("mechanic") == "compound" else "aislamiento",
            "f": {"push": "empuje", "pull": "tirón", "static": "estático"}.get(e.get("force"), ""),
            "p": tr.get("pasos") or [], "pe": e.get("instructions") or [],
        })
        if Image:
            for n in (0, 1):
                dst = f"{OUT_IMG}/{e['id']}-{n}.jpg"
                if os.path.exists(dst):
                    continue
                try:
                    data = urllib.request.urlopen(urllib.request.Request(IMG.format(id=e["id"], n=n), headers=UA), timeout=30).read()
                    im = Image.open(io.BytesIO(data)).convert("RGB")
                    im.thumbnail((420, 420))
                    im.save(dst, quality=78, optimize=True)
                    new_img += 1
                except Exception:
                    pass
    items.sort(key=lambda x: (x["g"], x["cat"] != "fuerza", x["t"] != "compuesto", x["n"]))
    json.dump({"total": len(items), "traducidos": sum(1 for i in items if i["p"]), "items": items},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"[EJ] {len(items)} ejercicios · {new_img} imágenes nuevas · {len(cache)} con técnica en español")


if __name__ == "__main__":
    main()
