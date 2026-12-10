"""Casos de E/S de una guía Python con la semántica de deckard-python (su especificación §3).

dredd no compara la salida por su cuenta: corre `deckard-python casos <ejercicio> --programa
<id>.py --ocultos --json`, que reemplaza `input()` (sus mensajes no cuentan), compara por
`lineas`, `exacto` o `numeros` según `comparar` del ejercicio y da el veredicto de cada caso.
Es la misma semántica que «Probar casos» de hijitus y que `deckard verify`.

Una entrega de hijitus (`docs/banco-ejercicios.md` §6 de hijitus) trae un `<id>.py` por
ejercicio, cada uno con una cabecera de comentario con el sha256 del código, y un
`entrega.json`; `evidencia_hijitus` los verifica para el informe.
"""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

INICIO = "# --- hijitus: entrega ---"
FIN = "# --- fin de la cabecera ---"

TEXTO_VEREDICTO = {
    "ok": "bien",
    "distinto": "la salida no coincide con la esperada",
    "error": "terminó con un error",
    "tiempo": "superó el tiempo límite",
    "entrada": "pidió más datos de los que trae el caso",
}


def comando_deckard_python() -> Optional[List[str]]:
    """Cómo llamar a deckard-python: `DECKARD_PYTHON`, el comando en el PATH o el módulo instalado."""
    env = os.environ.get("DECKARD_PYTHON", "").strip()
    if env:
        return shlex.split(env)
    exe = shutil.which("deckard-python")
    if exe:
        return [exe]
    try:
        import deckard_python  # noqa: F401
    except ImportError:
        return None
    return [sys.executable, "-m", "deckard_python"]


def archivo_del_ejercicio(ejercicio_id: str, fuentes: List[Path]) -> Optional[Path]:
    """El `<id>.py` del ejercicio (el nombre que usa hijitus); si no está, uno que lo contenga."""
    norm = ejercicio_id.lower().replace("-", "_")
    for f in fuentes:
        if f.stem.lower().replace("-", "_") == norm:
            return f
    for f in fuentes:
        stem = f.stem.lower().replace("-", "_")
        if norm in stem or (len(stem) > 3 and stem in norm):
            return f
    return None


def _dir_con_casos(ex: Any, tmp: Path) -> Path:
    """El directorio del ejercicio en el banco (con sus ocultos y su `comparar`), o uno armado
    con los casos que trae la guía."""
    d = getattr(ex, "exercise_dir", None)
    if d and (Path(d) / "tests").is_dir():
        return Path(d)
    dest = tmp / f"ej_{ex.id}"
    (dest / "tests").mkdir(parents=True, exist_ok=True)
    for i, tc in enumerate(getattr(ex, "test_cases", None) or [], 1):
        nombre = str(tc.get("nombre") or f"{i:02d}")
        (dest / "tests" / f"{nombre}.in").write_text(str(tc.get("entrada", "")), encoding="utf-8")
        (dest / "tests" / f"{nombre}.out").write_text(str(tc.get("salida", "")), encoding="utf-8")
    return dest


def _caso_fallido(nombre: str, mensaje: str) -> Dict[str, Any]:
    return {"name": nombre, "passed": False, "return_code": -1, "timed_out": False, "memory_leak": False,
            "sanitizer_error": mensaje}


def correr_casos_ejercicio(ex: Any, programa: Optional[Path], cmd: List[str], tmp: Path,
                           timeout: float = 120.0) -> List[Dict[str, Any]]:
    """Los casos del ejercicio contra `programa`, como casos de dredd (`<id> / <caso>`)."""
    if programa is None:
        return [_caso_fallido(f"{ex.id} / (sin archivo)", f"La entrega no trae {ex.id}.py.")]
    dir_ej = _dir_con_casos(ex, tmp)
    try:
        proc = subprocess.run(cmd + ["casos", str(dir_ej), "--programa", str(programa), "--ocultos", "--json"],
                              capture_output=True, text=True, timeout=timeout)
        datos = json.loads(proc.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return [_caso_fallido(f"{ex.id} / deckard-python", f"No se pudo correr deckard-python: {exc}")]
    if datos.get("error"):
        return [_caso_fallido(f"{ex.id} / deckard-python", str(datos["error"]))]
    casos: List[Dict[str, Any]] = []
    for c in datos.get("casos") or []:
        veredicto = str(c.get("veredicto"))
        # Las opacas de pruebas.yaml (deckard-python §3.5) tampoco muestran sus datos.
        reservado = bool(c.get("oculto") or c.get("verificacion") or c.get("opaca"))
        tipo = (" (oculto)" if c.get("oculto") else " (verificación)" if c.get("verificacion")
                else " (opaca)" if c.get("opaca") else "")
        caso: Dict[str, Any] = {
            "name": f"{ex.id} / {c.get('nombre')}{tipo}",
            "passed": veredicto == "ok",
            "verdict": veredicto,
            "return_code": 0 if veredicto in ("ok", "distinto") else 1,
            "timed_out": veredicto == "tiempo",
            "memory_leak": False,
            "hidden": reservado,
        }
        if not reservado:
            if c.get("tipo") == "funcion":
                # La entrada es la llamada, y lo esperado y lo obtenido, los valores (repr).
                caso.update(call=c.get("entrada", ""), expected_output=c.get("esperada", ""),
                            actual_output=c.get("obtenida", ""))
                if "salida_esperada" in c:
                    caso.update(expected_printed=c.get("salida_esperada", ""),
                                actual_printed=c.get("salida_obtenida", ""))
            else:
                caso.update(input_data=c.get("entrada", ""), expected_output=c.get("esperada", ""),
                            actual_output=c.get("obtenida", ""))
        if c.get("mensaje"):
            # El mensaje de bien o de mal que escribió el docente.
            caso["message"] = str(c["mensaje"])
        if veredicto != "ok":
            detalle = TEXTO_VEREDICTO.get(veredicto, veredicto)
            if c.get("error"):
                detalle += f": {c['error']}" + (f" (línea {c['linea']})" if c.get("linea") else "")
            caso["sanitizer_error"] = detalle
        casos.append(caso)
    return casos


def correr_casos_guia(guide: Any, fuentes: List[Path]) -> Optional[List[Dict[str, Any]]]:
    """Los casos de cada ejercicio de la guía contra su `<id>.py`. None si no hay deckard-python
    (el adaptador vuelve a su comparación propia)."""
    cmd = comando_deckard_python()
    if cmd is None:
        return None
    resultados: List[Dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="dredd-py-") as tmp:
        for ex in getattr(guide, "exercises", None) or []:
            d = getattr(ex, "exercise_dir", None)
            tiene = bool(getattr(ex, "test_cases", None)) or bool(d and (Path(d) / "tests").is_dir())
            if not tiene:
                continue
            resultados.extend(correr_casos_ejercicio(ex, archivo_del_ejercicio(ex.id, fuentes), cmd, Path(tmp)))
    return resultados


# ------------------------------------------------------------------ evidencia de hijitus

def separar_cabecera(texto: str) -> tuple[Optional[Dict[str, str]], str]:
    """La cabecera de hijitus (campos) y el código que le sigue; sin cabecera, (None, texto)."""
    if not texto.startswith(INICIO + "\n"):
        return None, texto
    fin = texto.find("\n" + FIN + "\n")
    if fin < 0:
        return None, texto
    campos: Dict[str, str] = {}
    for linea in texto[len(INICIO) + 1:fin].split("\n"):
        if linea.startswith("# ") and ": " in linea:
            k, v = linea[2:].split(": ", 1)
            campos[k] = v
    return campos, texto[fin + len(FIN) + 2:]


def evidencia_hijitus(ruta: Path, fuentes: List[Path]) -> Optional[Dict[str, Any]]:
    """Lo que dice `entrega.json` de hijitus y si cada `.py` coincide con su sha256.

    Un `.py` cambiado después de entregar (a mano, o por otro programa) no coincide con su
    cabecera: no es un error de la entrega, pero conviene mirarlo.
    """
    candidatos = sorted(p for p in ruta.rglob("entrega.json") if p.is_file())
    if not candidatos:
        return None
    try:
        datos = json.loads(candidatos[0].read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"valida": False, "motivo": "entrega.json no es JSON válido", "ejercicios": []}
    if not isinstance(datos, dict) or datos.get("generador") != "hijitus":
        return None
    por_nombre = {f.name: f for f in fuentes}
    ejercicios: List[Dict[str, Any]] = []
    for e in datos.get("ejercicios") or []:
        if not isinstance(e, dict):
            continue
        archivo = e.get("archivo")
        item: Dict[str, Any] = {
            "id": e.get("id"), "titulo": e.get("titulo"), "estado": e.get("estado"), "archivo": archivo,
            "pistas": e.get("pistas"), "pruebas": e.get("pruebas"), "sha256": e.get("sha256"),
        }
        f = por_nombre.get(str(archivo)) if archivo else None
        if f is None:
            item["integridad"] = "sin archivo" if archivo else "sin código"
        else:
            cab, codigo = separar_cabecera(f.read_text(encoding="utf-8", errors="replace"))
            real = hashlib.sha256(codigo.encode("utf-8")).hexdigest()
            if cab is None:
                item["integridad"] = "sin cabecera"
            elif real == cab.get("sha256") == e.get("sha256"):
                item["integridad"] = "ok"
            else:
                item["integridad"] = "modificado"
        ejercicios.append(item)
    return {
        "valida": True,
        "guia": datos.get("guia"),
        "alumno": datos.get("alumno"),
        "fecha": datos.get("fecha"),
        "ejercicios": ejercicios,
    }


def hallazgos_de_evidencia(ev: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Avisos del informe: archivos que no coinciden con lo que hijitus registró al entregar."""
    if not ev:
        return []
    if not ev.get("valida"):
        return [{"herramienta": "dredd-py", "codigo": "DPY101", "categoria": "entrega", "severidad": "info",
                 "mensaje": f"La entrega de hijitus no se pudo leer: {ev.get('motivo')}."}]
    salida = []
    for e in ev.get("ejercicios", []):
        if e.get("integridad") in ("modificado", "sin cabecera"):
            salida.append({
                "herramienta": "dredd-py", "codigo": "DPY102", "categoria": "entrega", "severidad": "info",
                "archivo": e.get("archivo"), "linea": 1,
                "mensaje": (f"{e.get('archivo')} no coincide con el sha256 que registró hijitus al entregar "
                            f"({e.get('integridad')}): se cambió después de armar la entrega."),
                "sugerencia": "Volvé a entregar desde hijitus (Archivo › Entregar la guía…) sin tocar el zip.",
            })
    return salida
