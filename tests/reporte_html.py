"""Generador del reporte HTML (solo librería estándar, sin plugins).

Produce un único archivo autocontenido: resumen, tabla de resultados por historia
de usuario y la captura de pantalla de cada escenario incrustada.
"""
import html
import re
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Resultado:
    nodeid: str
    nombre: str
    descripcion: str
    estado: str            # "passed" | "failed" | "error"
    duracion: float
    captura_b64: str = ""  # PNG en base64
    detalle_error: str = ""


def _historia(nombre):
    m = re.search(r"HU(\d+)", nombre)
    return f"HU-{m.group(1)}" if m else "-"


def _tipo(nombre):
    n = nombre.lower()
    if "camino_feliz" in n:
        return "Camino feliz"
    if "negativ" in n:
        return "Negativa"
    if "limite" in n:
        return "Límite"
    return "-"


ETIQUETA = {"passed": "PASSED", "failed": "FAILED", "error": "ERROR"}

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:"Segoe UI",system-ui,sans-serif;background:#f4f7f7;color:#1b2a30}
header{background:#12303b;color:#fff;padding:1.2rem 2rem}header h1{margin:0;font-size:1.4rem}
header p{margin:.3rem 0 0;color:#b7d3d0;font-size:.9rem}
main{max-width:1200px;margin:1.5rem auto;padding:0 1.2rem}
.resumen{display:flex;gap:1rem;flex-wrap:wrap;margin-bottom:1.2rem}
.caja{background:#fff;border:1px solid #d5dedf;border-radius:10px;padding:.8rem 1.4rem;min-width:140px}
.caja b{display:block;font-size:1.8rem}.caja span{font-size:.85rem;color:#4a6168}
.caja.ok b{color:#146c43}.caja.mal b{color:#b42318}
.filtros{margin-bottom:.8rem}.filtros button{border:1px solid #9fb2b5;background:#fff;border-radius:6px;padding:.35rem .9rem;margin-right:.4rem;cursor:pointer;font-size:.9rem}
.filtros button.act{background:#0f766e;color:#fff;border-color:#0f766e}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid #d5dedf;border-radius:10px;overflow:hidden}
th,td{text-align:left;padding:.6rem .7rem;border-bottom:1px solid #e3eaea;vertical-align:top;font-size:.9rem}
th{background:#eaf1f1;color:#38535a;font-size:.8rem;text-transform:uppercase;letter-spacing:.3px}
.estado{display:inline-block;padding:.15rem .6rem;border-radius:999px;font-weight:700;font-size:.78rem}
.passed .estado{background:#e1f4ea;color:#146c43}.failed .estado,.error .estado{background:#fdecea;color:#b42318}
.nombre{font-weight:600;word-break:break-word}.desc{color:#4a6168;font-size:.85rem;margin-top:.15rem}
details summary{cursor:pointer;color:#0f766e;font-weight:600}
details img{max-width:560px;width:100%;border:1px solid #d5dedf;border-radius:6px;margin-top:.5rem}
pre{background:#1b2a30;color:#f3d6d3;padding:.7rem;border-radius:6px;overflow:auto;font-size:.8rem;max-height:260px}
"""

JS = """
function filtrar(estado,btn){
  document.querySelectorAll('.filtros button').forEach(b=>b.classList.remove('act'));btn.classList.add('act');
  document.querySelectorAll('tbody tr').forEach(tr=>{tr.style.display=(estado==='todos'||tr.classList.contains(estado))?'':'none'});
}
"""


def generar_reporte(resultados, ruta, titulo, inicio, duracion_total):
    e = html.escape
    total = len(resultados)
    ok = sum(r.estado == "passed" for r in resultados)
    mal = total - ok

    filas = []
    for r in resultados:
        extra = ""
        if r.captura_b64:
            extra += ('<details><summary>Ver captura</summary>'
                      f'<img alt="Captura de {e(r.nombre)}" src="data:image/png;base64,{r.captura_b64}"></details>')
        if r.detalle_error:
            extra += f"<details open><summary>Detalle del error</summary><pre>{e(r.detalle_error)}</pre></details>"
        filas.append(
            f'<tr class="{r.estado}"><td><span class="estado">{ETIQUETA.get(r.estado, r.estado.upper())}</span></td>'
            f"<td>{_historia(r.nombre)}</td><td>{_tipo(r.nombre)}</td>"
            f'<td><div class="nombre">{e(r.nombre)}</div><div class="desc">{e(r.descripcion)}</div></td>'
            f"<td>{r.duracion:.2f} s</td><td>{extra}</td></tr>"
        )

    documento = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title><style>{CSS}</style></head><body>
<header><h1>{e(titulo)}</h1>
<p>Generado el {inicio.strftime('%d/%m/%Y a las %H:%M:%S')} · Duración total: {duracion_total:.1f} s</p></header>
<main>
<div class="resumen">
  <div class="caja"><b>{total}</b><span>Pruebas ejecutadas</span></div>
  <div class="caja ok"><b>{ok}</b><span>Aprobadas</span></div>
  <div class="caja mal"><b>{mal}</b><span>Fallidas / con error</span></div>
</div>
<div class="filtros">
  <button class="act" onclick="filtrar('todos',this)">Todas</button>
  <button onclick="filtrar('passed',this)">Aprobadas</button>
  <button onclick="filtrar('failed',this)">Fallidas</button>
</div>
<table><thead><tr><th>Estado</th><th>Historia</th><th>Tipo</th><th>Prueba</th><th>Duración</th><th>Evidencia</th></tr></thead>
<tbody>{''.join(filas)}</tbody></table>
</main><script>{JS}</script></body></html>"""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(documento, encoding="utf-8")
