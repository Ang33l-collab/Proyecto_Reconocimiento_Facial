import os
import sqlite3
from datetime import datetime

import numpy as np
from config import RUTA_DB

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_ASISTENCIA = os.path.join(BASE_DIR, "database", "asistencia.db")


def conectar():
    con = sqlite3.connect(RUTA_DB, timeout=10)
    con.execute("PRAGMA foreign_keys = ON")
    return con


def preparar_tablas():
    con = conectar()

    try:
        con.execute("""
            CREATE TABLE IF NOT EXISTS embeddings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                persona_id INTEGER NOT NULL,
                vector BLOB NOT NULL,
                fecha_registro TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(persona_id)
                    REFERENCES personas(id) ON DELETE CASCADE
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS accesos_externos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,
                hora TEXT NOT NULL,
                mejor_similitud REAL
            )
        """)

        con.commit()

    finally:
        con.close()


def buscar_persona(identificador):
    con = conectar()

    try:
        return con.execute(
            """
            SELECT id, nombre, categoria, activo
            FROM personas
            WHERE identificador = ?
            """,
            (identificador,)
        ).fetchone()

    finally:
        con.close()


def contar_embeddings(persona_id):
    con = conectar()

    try:
        return con.execute(
            "SELECT COUNT(*) FROM embeddings WHERE persona_id = ?",
            (persona_id,)
        ).fetchone()[0]

    finally:
        con.close()


def borrar_embeddings(persona_id):
    con = conectar()

    try:
        con.execute(
            "DELETE FROM embeddings WHERE persona_id = ?",
            (persona_id,)
        )
        con.commit()

    finally:
        con.close()


def guardar_embeddings(persona_id, vectores):
    registros = [
        (
            persona_id,
            np.asarray(v, dtype=np.float32).reshape(-1).tobytes()
        )
        for v in vectores
    ]

    con = conectar()

    try:
        con.executemany(
            """
            INSERT INTO embeddings (persona_id, vector)
            VALUES (?, ?)
            """,
            registros
        )

        con.commit()

    finally:
        con.close()


def cargar_embeddings():
    """
    Carga los rostros registrados y sus características.
    """

    con = conectar()

    try:
        filas = con.execute("""
            SELECT
                e.vector,
                p.id,
                p.nombre,
                p.categoria
            FROM embeddings e
            JOIN personas p
                ON p.id = e.persona_id
            WHERE p.activo = 1
        """).fetchall()

    finally:
        con.close()

    if not filas:
        return np.zeros((0, 128), dtype=np.float32), []

    matriz = np.vstack([
        np.frombuffer(fila[0], dtype=np.float32)
        for fila in filas
    ]).astype(np.float32)

    normas = np.linalg.norm(matriz, axis=1, keepdims=True)
    normas[normas == 0] = 1.0

    matriz /= normas

    info = [
        (fila[1], fila[2], fila[3])
        for fila in filas
    ]

    return matriz, info


def registrar_acceso(persona_id, evento="ENTRADA"):
    ahora = datetime.now()
    con = conectar()

    try:
        con.execute("""
            INSERT INTO accesos (
                persona_id,
                fecha,
                hora,
                evento
            )
            VALUES (?, ?, ?, ?)
        """, (
            persona_id,
            ahora.strftime("%Y-%m-%d"),
            ahora.strftime("%H:%M:%S"),
            evento
        ))

        con.commit()

    finally:
        con.close()


def registrar_externo(mejor_similitud):
    ahora = datetime.now()
    con = conectar()

    try:
        con.execute("""
            INSERT INTO accesos_externos (
                fecha,
                hora,
                mejor_similitud
            )
            VALUES (?, ?, ?)
        """, (
            ahora.strftime("%Y-%m-%d"),
            ahora.strftime("%H:%M:%S"),
            float(mejor_similitud)
        ))

        con.commit()

    finally:
        con.close()


def obtener_persona_completa(persona_id):
    """
    Consulta la informacion de la persona reconocida.

    Primero busca en control_acceso.db.
    Si es alumno, tambien consulta asistencia.db.
    """

    con = conectar()

    try:
        fila = con.execute("""
            SELECT
                id,
                identificador,
                nombre,
                categoria,
                rol_cargo,
                area,
                activo
            FROM personas
            WHERE id = ?
        """, (persona_id,)).fetchone()

    finally:
        con.close()

    if fila is None:
        return None

    persona = {
        "id": fila[0],
        "identificador": fila[1],
        "nombre": fila[2],
        "categoria": fila[3],
        "rol_cargo": fila[4],
        "area": fila[5],
        "activo": bool(fila[6]),
        "carrera": None,
        "semestre": None,
        "datos_academicos": False
    }

    if (
        persona["categoria"] == "ALUMNO"
        and os.path.isfile(RUTA_ASISTENCIA)
    ):
        con = sqlite3.connect(RUTA_ASISTENCIA, timeout=10)

        try:
            alumno = con.execute("""
                SELECT
                    matricula,
                    carrera,
                    semestre,
                    activo
                FROM alumnos
                WHERE matricula = ?
            """, (
                persona["identificador"],
            )).fetchone()

            if alumno:
                persona["carrera"] = alumno[1]
                persona["semestre"] = alumno[2]
                persona["datos_academicos"] = True

        except sqlite3.Error as exc:
            print(
                f"[AVISO] No se pudo leer asistencia.db: {exc}"
            )

        finally:
            con.close()

    return persona
