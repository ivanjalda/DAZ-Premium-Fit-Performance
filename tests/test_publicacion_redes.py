"""Pruebas sin internet (todo simulado) de la publicación automática con 2 horas para pararla.

Ejecutar desde la raíz del repositorio:  python tests/test_publicacion_redes.py
"""
import ast
import datetime
import json
import os
import shutil
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))

import meta_publisher as mp  # noqa: E402
import pedir_aprobacion as aviso  # noqa: E402
from revision_redes import revisar  # noqa: E402

AHORA = datetime.datetime(2026, 12, 7, 7, 0, tzinfo=datetime.timezone.utc)
D = "2026-12-07"
CAPTION_OK = ("Elige tu programa\n\nElige los días que puedes entrenar y recibe la rutina de cada día.\n\n"
              "⭐ Packs desde 1,99 €/mes · 7 días gratis · https://dazperformance.com/premium.html\n\n"
              "🇬🇧 Choose your program. Pick the days you can train and get the routine for each day.\n"
              "⭐ Packs from €1.99/month · 7 days free\n\n#DAZPerformance #fitness #gym")


def jpeg(path, w=1080, h=1080):
    """JPEG mínimo válido para la lectura básica de revision_redes."""
    app0 = b"\xff\xe0" + (16).to_bytes(2, "big") + b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    sof = b"\xff\xc0" + (17).to_bytes(2, "big") + b"\x08" + h.to_bytes(2, "big") + w.to_bytes(2, "big") + b"\x03" + b"\x01\x11\x00" * 3
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\xff\xd8" + app0 + sof + b"\x00" * 20000 + b"\xff\xd9")


def post(d=D, caption=CAPTION_OK, title="ELIGE TU PROGRAMA"):
    return {"date": d, "title": title, "caption": caption,
            "link": f"https://dazperformance.com/premium.html?utm_campaign={d}",
            "image": f"https://dazperformance.com/social/img/{d}.jpg",
            "image_story": f"https://dazperformance.com/social/img/{d}-story.jpg",
            "video": f"https://dazperformance.com/social/video/{d}.mp4"}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.cwd = os.getcwd()
        os.chdir(self.tmp)
        os.makedirs("social/img")
        self.tg = []          # mensajes de Telegram simulados
        self.meta = []        # llamadas a Meta simuladas
        self.veto_estado = "none"
        self._orig = (aviso.telegram, mp.veto, mp.call, mp.reachable, mp.TOKEN, mp.IG, mp.FOTOS_DESDE, mp.prepare)

        def fake_tg(metodo, datos):
            self.tg.append((metodo, datos))
            return {"message_id": 42, "chat": {"id": 5568511513}, "photo": [{}]}

        def fake_call(path, params, method="POST"):
            self.meta.append((path, params, method))
            if path.endswith("/media"):
                return {"id": "c1"}
            if path.endswith("/media_publish"):
                return {"id": "m1"}
            if method == "GET" and params.get("fields") == "permalink":
                return {"permalink": "https://www.instagram.com/p/XYZ/"}
            if method == "GET" and params.get("fields") == "status_code":
                return {"status_code": "FINISHED"}
            if path.endswith("/photos"):
                return {"id": "1", "post_id": "111_222"}
            if path.endswith("/videos"):
                return {"id": "333"}
            return {}

        aviso.telegram = fake_tg
        mp.veto = lambda d: self.veto_estado
        mp.call = fake_call
        mp.reachable = lambda url: True
        mp.prepare = lambda: None
        mp.TOKEN, mp.IG, mp.FOTOS_DESDE = "x", "ig1", "2026-01-01"
        mp.done.clear(); mp.errors.clear(); mp.links.clear()

    def tearDown(self):
        aviso.telegram, mp.veto, mp.call, mp.reachable, mp.TOKEN, mp.IG, mp.FOTOS_DESDE, mp.prepare = self._orig
        os.chdir(self.cwd)
        shutil.rmtree(self.tmp)

    def escribir(self, posts):
        for p in posts:
            jpeg(f"social/img/{p['date']}.jpg")
        json.dump(posts, open("social/posts.json", "w", encoding="utf-8"), ensure_ascii=False)

    def cola(self):
        return json.load(open("social/cola.json", encoding="utf-8"))

    def preparar_ok(self):
        self.escribir([post()])
        posts = aviso.cargar(aviso.POSTS, [])
        cola = {}
        aviso.preparar(posts[0], posts, cola, AHORA)
        aviso.guardar_cola(cola)
        self.tg.clear()


class TestFlujo(Base):
    def test_1_pasa_revision_manda_vista_previa_con_boton(self):
        self.escribir([post()])
        posts = aviso.cargar(aviso.POSTS, [])
        cola = {}
        e = aviso.preparar(posts[0], posts, cola, AHORA)
        self.assertEqual(e["estado"], "en_espera")
        self.assertEqual(e["publicar_desde"], (AHORA + datetime.timedelta(hours=2)).isoformat())
        metodo, datos = self.tg[0]
        self.assertEqual(metodo, "sendPhoto")
        botones = datos["reply_markup"]["inline_keyboard"]
        self.assertEqual(botones, [[{"text": "🚫 No publicar", "callback_data": f"pub_no_{D}"}]])
        self.assertNotIn("Sí", datos["caption"])
        self.assertEqual(len(self.tg), 1)
        print("\n[1] Pasa → vista previa:", metodo, botones, "| sale desde", e["publicar_desde"])

    def test_2_veto_nunca_se_publica(self):
        self.preparar_ok()
        self.veto_estado = "no"
        mp.main(AHORA + datetime.timedelta(minutes=30))
        self.assertEqual(self.cola()[D]["estado"], "cancelada")
        self.assertTrue(any(m == "editMessageCaption" and "Cancelada" in d["caption"] for m, d in self.tg))
        # Aunque luego pasen las horas y el botón ya no diga nada, sigue cancelada
        self.veto_estado = "none"
        mp.main(AHORA + datetime.timedelta(hours=5))
        mp.main(AHORA + datetime.timedelta(hours=9))
        self.assertEqual(self.meta, [])
        self.assertEqual(self.cola()[D]["estado"], "cancelada")
        print("\n[2] Veto → nunca: estado", self.cola()[D]["estado"], "| llamadas a Meta:", len(self.meta),
              "| mensaje:", [d.get("caption") for m, d in self.tg if m == "editMessageCaption"])

    def test_3_antes_de_2_horas_espera_y_despues_publica(self):
        self.preparar_ok()
        mp.main(AHORA + datetime.timedelta(hours=1, minutes=59))
        self.assertEqual(self.meta, [])
        self.assertEqual(self.cola()[D]["estado"], "en_espera")
        mp.main(AHORA + datetime.timedelta(hours=2, minutes=1))
        self.assertEqual(self.cola()[D]["estado"], "publicada")
        publicados = [p for p, _, m in self.meta if m == "POST"]
        self.assertIn("ig1/media_publish", publicados)
        self.assertIn(f"{mp.PAGE}/photos", publicados)
        envios = [d["text"] for m, d in self.tg if m == "sendMessage"]
        self.assertEqual(len(envios), 1)
        self.assertIn("https://www.instagram.com/p/XYZ/", envios[0])
        self.assertIn("https://www.facebook.com/111_222", envios[0])
        self.assertTrue(any(m == "editMessageCaption" and "Publicada" in d["caption"] for m, d in self.tg))
        # No se publica dos veces
        n = len(self.meta)
        self.tg.clear()
        mp.main(AHORA + datetime.timedelta(hours=3))
        self.assertEqual(len(self.meta), n)
        self.assertEqual([m for m, _ in self.tg], [])
        print("\n[3] Caducada sin veto → publicada. Mensaje:\n" + envios[0])

    def test_4_publica_ya_si_el_dueno_dice_publica(self):
        self.preparar_ok()
        self.veto_estado = "yes"
        mp.main(AHORA + datetime.timedelta(minutes=10))
        self.assertEqual(self.cola()[D]["estado"], "publicada")

    def test_5_sin_poder_leer_el_boton_no_publica(self):
        self.preparar_ok()
        self.veto_estado = None
        mp.main(AHORA + datetime.timedelta(hours=3))
        mp.main(AHORA + datetime.timedelta(hours=4))
        self.assertEqual(self.meta, [])
        self.assertEqual(len([1 for m, _ in self.tg if m == "sendMessage"]), 1)  # avisa una sola vez

    def test_6_falla_revision_motivo_y_no_se_publica(self):
        malo = post(caption="Con DAZMOND y resultados garantizados. Visita https://dazmond.com #gym")
        self.escribir([malo])
        posts = aviso.cargar(aviso.POSTS, [])
        cola = {}
        e = aviso.preparar(posts[0], posts, cola, AHORA)
        aviso.guardar_cola(cola)
        self.assertEqual(e["estado"], "rechazada")
        self.assertEqual([m for m, _ in self.tg], ["sendMessage"])
        texto = self.tg[0][1]["text"]
        for trozo in ("no sale", "DAZMOND", "inglés", "garantizados", "dazmond.com"):
            self.assertIn(trozo, texto)
        mp.main(AHORA + datetime.timedelta(hours=5))
        self.assertEqual(self.meta, [])
        print("\n[4] Falla → motivo:", texto)


class TestRevision(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        jpeg(os.path.join(self.tmp, f"social/img/{D}.jpg"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def r(self, p, posts=()):
        return revisar(p, list(posts) + [p], raiz=self.tmp, comprobar_web=False, ahora=AHORA)

    def test_ok(self):
        self.assertEqual(self.r(post()), [])

    def test_otras_marcas(self):
        for marca in ("Valmont", "Nexus", "LinguaTurbo", "Aurora Alma", "SportEVLab", "DAZ Premium Fit", "Study Analytic"):
            self.assertTrue(any("otra marca" in m for m in self.r(post(caption=CAPTION_OK + " " + marca))), marca)

    def test_enlace_no_aprobado(self):
        self.assertTrue(any("web no aprobada" in m for m in self.r(post(caption=CAPTION_OK + " https://buy.stripe.com/x"))))

    def test_solo_espanol(self):
        self.assertIn("falta el texto en inglés", self.r(post(caption=CAPTION_OK.split("🇬🇧")[0])))

    def test_promesas_salud(self):
        for t in ("Esto cura la tendinitis", "Pierde 10 kg en 30 días", "Results guaranteed", "Treats diabetes"):
            self.assertNotEqual(self.r(post(caption=CAPTION_OK + " " + t)), [], t)

    def test_repetida_14_dias(self):
        antigua = post(d="2026-11-30")
        self.assertTrue(any("repite" in m for m in self.r(post(), [antigua])))
        muy_antigua = post(d="2026-11-01")
        self.assertEqual(self.r(post(), [muy_antigua]), [])

    def test_limite_instagram(self):
        self.assertTrue(any("demasiado largo" in m for m in self.r(post(caption=CAPTION_OK + " x" * 1200))))

    def test_imagen_no_oficial_o_rota(self):
        p = post()
        p["image"] = "https://otra-web.com/foto.jpg"
        self.assertTrue(any("imagen" in m for m in self.r(p)))
        with open(os.path.join(self.tmp, f"social/img/{D}.jpg"), "wb") as f:
            f.write(b"roto")
        self.assertIn("la imagen está dañada o no se abre", self.r(post()))

    def test_todas_las_publicaciones_reales_pasan(self):
        """Los 19 textos de social_daily.py (con su inglés) pasan la revisión."""
        with open(os.path.join(RAIZ, "scripts/social_daily.py"), encoding="utf-8") as f:
            src = f.read()
        ns = {}
        for n in ast.parse(src).body:
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in (
                    "POSTS", "EN", "EN_CTA", "HASHTAGS", "SITE", "PREMIUM"):
                exec(compile(ast.Module([n], []), "x", "exec"), ns)
        for kicker, title, body, bullets, lead in ns["POSTS"]:
            cap = (f"{title.capitalize()}\n\n{lead}\n\n⭐ Packs desde 1,99 €/mes · 7 días gratis · https://dazperformance.com/premium.html\n\n"
                   f"🇬🇧 {ns['EN'][title]}\n{ns['EN_CTA']}\n\n{ns['HASHTAGS']}")
            self.assertEqual(self.r(post(caption=cap, title=title)), [], title)


if __name__ == "__main__":
    unittest.main(verbosity=2)
