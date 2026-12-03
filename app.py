"""Catálogo de juegos indie - aplicación Flask usada como base para las pruebas Selenium.

Credenciales de prueba: usuario "admin" / clave "Admin123*"
"""
import os
import re
import sqlite3
from datetime import datetime
from functools import wraps

from flask import (Flask, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv("JUEGOS_DB", os.path.join(BASE_DIR, "juegos.db"))
MODO_PRUEBAS = os.getenv("APP_ENV") == "test"

USUARIO_VALIDO = "admin"
CLAVE_VALIDA = "Admin123*"

# Reglas de negocio (los tests de límites dependen de estos valores)
TITULO_MAX = 100
DESARROLLADOR_MAX = 60
ANIO_MIN = 1980
HORAS_MIN = 1
HORAS_MAX = 500

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "clave-solo-para-desarrollo")


# ------------------------------------------------------------------ base de datos
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def cerrar_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def iniciar_db():
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS juegos (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   titulo  TEXT NOT NULL,
                   desarrollador   TEXT NOT NULL,
                   anio    INTEGER NOT NULL,
                   horas INTEGER NOT NULL)"""
        )


# ------------------------------------------------------------------ utilidades
def login_requerido(vista):
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if not session.get("usuario"):
            return redirect(url_for("login"))
        return vista(*args, **kwargs)
    return envoltura


def anio_actual():
    return datetime.now().year


def validar_juego(form):
    """Devuelve (datos_limpios, errores). errores es un dict campo -> mensaje."""
    datos = {c: (form.get(c) or "").strip() for c in ("titulo", "desarrollador", "anio", "horas")}
    errores = {}

    if not datos["titulo"]:
        errores["titulo"] = "El título es obligatorio."
    elif len(datos["titulo"]) > TITULO_MAX:
        errores["titulo"] = f"El título no puede superar {TITULO_MAX} caracteres."

    if not datos["desarrollador"]:
        errores["desarrollador"] = "El desarrollador es obligatorio."
    elif len(datos["desarrollador"]) > DESARROLLADOR_MAX:
        errores["desarrollador"] = f"El desarrollador no puede superar {DESARROLLADOR_MAX} caracteres."

    if not datos["anio"]:
        errores["anio"] = "El año es obligatorio."
    elif not re.fullmatch(r"[0-9]+", datos["anio"]):
        errores["anio"] = "El año debe ser un número entero."
    elif not ANIO_MIN <= int(datos["anio"]) <= anio_actual():
        errores["anio"] = f"El año debe estar entre {ANIO_MIN} y {anio_actual()}."

    if not datos["horas"]:
        errores["horas"] = "El número de horas es obligatorio."
    elif not re.fullmatch(r"[0-9]+", datos["horas"]):
        errores["horas"] = "Las horas deben ser un número entero."
    elif not HORAS_MIN <= int(datos["horas"]) <= HORAS_MAX:
        errores["horas"] = f"Las horas deben estar entre {HORAS_MIN} y {HORAS_MAX}."

    return datos, errores


def existe_duplicado(titulo, desarrollador, excluir_id=None):
    """Compara título+desarrollador ignorando mayúsculas y acentos de mayúscula (casefold en Python)."""
    filas = get_db().execute("SELECT id, titulo, desarrollador FROM juegos").fetchall()
    return any(f["id"] != excluir_id
               and f["titulo"].casefold() == titulo.casefold()
               and f["desarrollador"].casefold() == desarrollador.casefold()
               for f in filas)


# ------------------------------------------------------------------ autenticación
@app.route("/")
def inicio():
    return redirect(url_for("listar_juegos" if session.get("usuario") else "login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        usuario = (request.form.get("usuario") or "").strip()
        clave = request.form.get("clave") or ""
        if not usuario or not clave:
            error = "Usuario y contraseña son obligatorios."
        elif usuario != USUARIO_VALIDO or clave != CLAVE_VALIDA:
            error = "Usuario o contraseña incorrectos."
        else:
            session["usuario"] = usuario
            return redirect(url_for("listar_juegos"))
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ------------------------------------------------------------------ CRUD de juegos
@app.route("/juegos")
@login_requerido
def listar_juegos():
    q = (request.args.get("q") or "").strip()
    sql, params = "SELECT * FROM juegos", ()
    if q:
        patron = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        sql += " WHERE titulo LIKE ? ESCAPE '\\' OR desarrollador LIKE ? ESCAPE '\\'"
        params = (patron, patron)
    juegos = get_db().execute(sql + " ORDER BY id", params).fetchall()
    return render_template("juegos.html", juegos=juegos, q=q, usuario=session["usuario"])


@app.route("/juegos/nuevo", methods=["GET", "POST"])
@login_requerido
def crear_juego():
    datos, errores = {"titulo": "", "desarrollador": "", "anio": "", "horas": ""}, {}
    if request.method == "POST":
        datos, errores = validar_juego(request.form)
        if not errores and existe_duplicado(datos["titulo"], datos["desarrollador"]):
            errores["general"] = "Ya existe un juego con ese título y desarrollador."
        if not errores:
            db = get_db()
            db.execute("INSERT INTO juegos (titulo, desarrollador, anio, horas) VALUES (?,?,?,?)",
                       (datos["titulo"], datos["desarrollador"], int(datos["anio"]), int(datos["horas"])))
            db.commit()
            flash("Juego creado correctamente.")
            return redirect(url_for("listar_juegos"))
    return render_template("formulario.html", modo="nuevo", datos=datos, errores=errores)


@app.route("/juegos/<int:juego_id>/editar", methods=["GET", "POST"])
@login_requerido
def editar_juego(juego_id):
    fila = get_db().execute("SELECT * FROM juegos WHERE id=?", (juego_id,)).fetchone()
    if fila is None:
        flash("El juego solicitado no existe.")
        return redirect(url_for("listar_juegos"))
    datos, errores = dict(fila), {}
    if request.method == "POST":
        datos, errores = validar_juego(request.form)
        if not errores and existe_duplicado(datos["titulo"], datos["desarrollador"], excluir_id=juego_id):
            errores["general"] = "Ya existe un juego con ese título y desarrollador."
        if not errores:
            db = get_db()
            db.execute("UPDATE juegos SET titulo=?, desarrollador=?, anio=?, horas=? WHERE id=?",
                       (datos["titulo"], datos["desarrollador"], int(datos["anio"]), int(datos["horas"]), juego_id))
            db.commit()
            flash("Juego actualizado correctamente.")
            return redirect(url_for("listar_juegos"))
    return render_template("formulario.html", modo="editar", datos=datos, errores=errores)


@app.route("/juegos/<int:juego_id>/eliminar", methods=["POST"])
@login_requerido
def eliminar_juego(juego_id):
    db = get_db()
    db.execute("DELETE FROM juegos WHERE id=?", (juego_id,))
    db.commit()
    flash("Juego eliminado correctamente.")
    return redirect(url_for("listar_juegos"))


# ------------------------------------------------------------------ apoyo para las pruebas
# Solo existen si la app se inicia con APP_ENV=test (lo hace tests/conftest.py).
if MODO_PRUEBAS:
    @app.route("/__test__/reset", methods=["POST"])
    def _reset():
        db = get_db()
        db.execute("DELETE FROM juegos")
        db.execute("DELETE FROM sqlite_sequence WHERE name='juegos'")
        db.commit()
        return jsonify(ok=True)

    @app.route("/__test__/seed", methods=["POST"])
    def _seed():
        db = get_db()
        for l in request.get_json():
            db.execute("INSERT INTO juegos (titulo, desarrollador, anio, horas) VALUES (?,?,?,?)",
                       (l["titulo"], l["desarrollador"], l["anio"], l["horas"]))
        db.commit()
        return jsonify(ok=True)


iniciar_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("APP_PORT", "5000")), debug=False)
