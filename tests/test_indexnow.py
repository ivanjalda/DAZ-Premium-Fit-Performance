"""Pruebas en seco del aviso a Bing (sin red)."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import indexnow  # noqa: E402


def test_llave_publica_en_la_raiz():
    k = indexnow.llave()
    assert k and len(k) == 32
    assert open(os.path.join(indexnow.ROOT, k + ".txt")).read().strip() == k


def test_mapa_del_sitio_solo_del_dominio():
    urls = indexnow.urls_del_mapa()
    assert len(urls) > 100
    assert all(u.startswith("https://dazperformance.com") for u in urls)
    assert "https://dazperformance.com/online-personal-trainer.html" in urls


def test_solo_nuevas_tras_la_primera_vez():
    todas = ["https://dazperformance.com/a", "https://dazperformance.com/b"]
    assert indexnow.preparar({"enviadas": []}, todas) == todas
    assert indexnow.preparar({"enviadas": todas[:1]}, todas) == todas[1:]
    assert indexnow.preparar({"enviadas": todas}, todas) == todas


def test_llave_falsa_no_vale():
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "0" * 32 + ".txt"), "w").write("otra cosa")
        assert indexnow.llave(d) is None


def test_en_seco_no_guarda_nada():
    antes = os.path.exists(indexnow.ESTADO)
    assert indexnow.main(["--seco", "--forzar"]) == 0
    assert os.path.exists(indexnow.ESTADO) == antes


if __name__ == "__main__":
    n = 0
    for nombre, f in list(globals().items()):
        if nombre.startswith("test_"):
            f(); n += 1; print("OK", nombre)
    print(f"{n} pruebas OK")
