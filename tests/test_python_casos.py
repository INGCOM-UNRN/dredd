"""Guías Python: los casos con la semántica de deckard-python y la evidencia de una entrega de
hijitus (hijitus, docs/banco-ejercicios.md §6 y §6.1)."""

import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

import pytest

from dredd.core.guide_integration import ActivityGuide, GuideExercise
from dredd.core.lenguajes.python import AdaptadorPython
from dredd.core.lenguajes.python_casos import (
    archivo_del_ejercicio,
    correr_casos_guia,
    evidencia_hijitus,
    hallazgos_de_evidencia,
    separar_cabecera,
)

SUMA = 'a = int(input("A: "))\nb = int(input("B: "))\nprint(a + b)\n'


def _con_cabecera(codigo: str, legajo: str = "FAI-1") -> str:
    sha = hashlib.sha256(codigo.encode()).hexdigest()
    return (
        "# --- hijitus: entrega ---\n# guía: Primeros (b/g)\n# ejercicio: Suma (suma)\n"
        f"# alumno: Ana · legajo: {legajo}\n# fecha: 2026-12-09T12:00:00.000Z\n# sha256: {sha}\n"
        "# --- fin de la cabecera ---\n" + codigo
    )


def _entrega(d: Path, codigo: str = SUMA) -> Path:
    d.mkdir(parents=True, exist_ok=True)
    (d / "suma.py").write_text(_con_cabecera(codigo), encoding="utf-8")
    json_ = {
        "formato": 1, "generador": "hijitus", "banco": "b", "guia": {"id": "g", "nombre": "Primeros"},
        "alumno": {"nombre": "Ana", "legajo": "FAI-1"}, "fecha": "2026-12-09T12:00:00.000Z",
        "ejercicios": [
            {"id": "suma", "titulo": "Suma", "archivo": "suma.py", "estado": "bien",
             "sha256": hashlib.sha256(codigo.encode()).hexdigest(), "pistas": 1,
             "pruebas": {"bien": 2, "total": 2, "fecha": "x", "al_dia": True, "veredictos": []}},
            {"id": "resta", "titulo": "Resta", "archivo": None, "estado": "nuevo", "sha256": None,
             "pistas": 0, "pruebas": None},
        ],
    }
    (d / "entrega.json").write_text(json.dumps(json_), encoding="utf-8")
    return d


def _guia(tmp: Path) -> ActivityGuide:
    ej = tmp / "banco" / "suma"
    (ej / "tests" / "ocultos").mkdir(parents=True)
    (ej / "tests" / "01.in").write_text("2\n3\n")
    (ej / "tests" / "01.out").write_text("5\n")
    (ej / "tests" / "ocultos" / "02.in").write_text("-1\n1\n")
    (ej / "tests" / "ocultos" / "02.out").write_text("0\n")
    return ActivityGuide(nombre="g", guide_dir=tmp, exercises=[GuideExercise(id="suma", exercise_dir=ej)])


def test_cabecera_y_evidencia(tmp_path):
    d = _entrega(tmp_path / "alumno")
    cab, codigo = separar_cabecera((d / "suma.py").read_text())
    assert codigo == SUMA and cab["alumno"] == "Ana · legajo: FAI-1"
    ev = evidencia_hijitus(d, [d / "suma.py"])
    assert ev["alumno"] == {"nombre": "Ana", "legajo": "FAI-1"}
    assert [(e["id"], e["integridad"]) for e in ev["ejercicios"]] == [("suma", "ok"), ("resta", "sin código")]
    assert hallazgos_de_evidencia(ev) == []
    # Cambiado después de entregar: aviso informativo, no error.
    (d / "suma.py").write_text((d / "suma.py").read_text() + "# después\n")
    ev = evidencia_hijitus(d, [d / "suma.py"])
    assert ev["ejercicios"][0]["integridad"] == "modificado"
    [h] = hallazgos_de_evidencia(ev)
    assert h["codigo"] == "DPY102" and h["severidad"] == "info"
    # Sin entrega.json de hijitus no hay evidencia.
    assert evidencia_hijitus(tmp_path / "otra", []) is None


def test_archivo_del_ejercicio(tmp_path):
    fs = [tmp_path / "par-o-impar.py", tmp_path / "suma_dos.py"]
    assert archivo_del_ejercicio("par-o-impar", fs) == fs[0]
    assert archivo_del_ejercicio("suma-dos", fs) == fs[1]
    assert archivo_del_ejercicio("resta", fs) is None


def test_casos_con_deckard_python_de_mentira(tmp_path, monkeypatch):
    """El contrato con deckard-python: cómo se lo llama y cómo se lee su JSON (los ocultos sin datos)."""
    falso = tmp_path / "dp.py"
    falso.write_text(
        "import json, sys\n"
        "a = sys.argv[1:]\n"
        "assert a[0] == 'casos' and a[2] == '--programa' and '--ocultos' in a and '--json' in a\n"
        "malo = 'malo' in open(a[3]).read()\n"
        "print(json.dumps({'schema_version': 1, 'ok': not malo, 'error': None, 'total': 2, 'bien': 1 if malo else 2,\n"
        "  'casos': [{'nombre': '01', 'oculto': False, 'verificacion': False, 'veredicto': 'ok', 'error': None, 'linea': None,\n"
        "             'entrada': '2\\n3\\n', 'esperada': '5\\n', 'obtenida': '5\\n'},\n"
        "            {'nombre': '02', 'oculto': True, 'verificacion': False, 'veredicto': 'distinto' if malo else 'ok', 'error': None, 'linea': None}]}))\n"
    )
    monkeypatch.setenv("DECKARD_PYTHON", f"{sys.executable} {falso}")
    guia = _guia(tmp_path)
    d = _entrega(tmp_path / "alumno")
    casos = correr_casos_guia(guia, [d / "suma.py"])
    assert [(c["name"], c["passed"]) for c in casos] == [("suma / 01", True), ("suma / 02 (oculto)", True)]
    assert casos[0]["expected_output"] == "5\n" and "expected_output" not in casos[1]
    (d / "suma.py").write_text("print('malo')\n")
    casos = correr_casos_guia(guia, [d / "suma.py"])
    assert casos[1]["passed"] is False and casos[1]["sanitizer_error"] == "la salida no coincide con la esperada"
    # Sin el archivo del ejercicio: un caso fallido que lo dice.
    [c] = correr_casos_guia(guia, [])
    assert c["passed"] is False and "suma.py" in c["sanitizer_error"]


def test_pruebas_yaml_con_deckard_python_de_mentira(tmp_path, monkeypatch):
    """Las de pruebas.yaml (deckard-python §3.5): las de función, las opacas sin datos y los mensajes."""
    falso = tmp_path / "dp.py"
    falso.write_text(
        "import json\n"
        "print(json.dumps({'schema_version': 1, 'ok': False, 'error': None, 'total': 2, 'bien': 0,\n"
        "  'casos': [{'nombre': 'f', 'tipo': 'funcion', 'oculto': False, 'verificacion': False, 'opaca': False,\n"
        "             'veredicto': 'distinto', 'error': None, 'linea': None, 'mensaje': 'Revisá el caso base.',\n"
        "             'entrada': 'suma(2, 3)', 'esperada': '5', 'obtenida': '6',\n"
        "             'salida_esperada': '', 'salida_obtenida': 'hola\\n'},\n"
        "            {'nombre': 'o', 'tipo': 'funcion', 'oculto': False, 'verificacion': False, 'opaca': True,\n"
        "             'veredicto': 'distinto', 'error': None, 'linea': None, 'mensaje': None}]}))\n"
    )
    monkeypatch.setenv("DECKARD_PYTHON", f"{sys.executable} {falso}")
    casos = correr_casos_guia(_guia(tmp_path), [_entrega(tmp_path / "alumno") / "suma.py"])
    assert [c["name"] for c in casos] == ["suma / f", "suma / o (opaca)"]
    f, o = casos
    assert f["call"] == "suma(2, 3)" and f["expected_output"] == "5" and f["actual_output"] == "6"
    assert f["actual_printed"] == "hola\n" and f["message"] == "Revisá el caso base." and "input_data" not in f
    assert o["hidden"] is True and "expected_output" not in o and "call" not in o and "message" not in o


def _deckard_python_real():
    if shutil.which("deckard-python"):
        return True
    try:
        import deckard_python  # noqa: F401
        return True
    except ImportError:
        return bool(os.environ.get("DECKARD_PYTHON"))


@pytest.mark.skipif(not _deckard_python_real(), reason="deckard-python no está instalado")
def test_adaptador_con_deckard_python(tmp_path):
    """Los mensajes de input() no cuentan: la suma con mensajes pasa, incluido el caso oculto."""
    guia = _guia(tmp_path)
    d = _entrega(tmp_path / "alumno")
    r = AdaptadorPython().evaluar_entrega(d, guide=guia)
    assert r["tests"]["total"] == 2 and r["tests"]["passed"] == 2, r["tests"]
    assert r["hijitus"]["ejercicios"][0]["integridad"] == "ok"
    assert AdaptadorPython().chequeos_doctor()[1][0] == "deckard-python"
