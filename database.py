import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_DB = os.path.join(BASE_DIR, "database", "asistencia.db")

os.makedirs(os.path.dirname(RUTA_DB), exist_ok=True)

con = sqlite3.connect(RUTA_DB)

try:
    con.execute("""
        CREATE TABLE IF NOT EXISTS alumnos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            matricula TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            carrera TEXT,
            semestre INTEGER,
            activo INTEGER DEFAULT 1
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS asistencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alumno_id INTEGER NOT NULL,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            estado TEXT DEFAULT 'Presente',
            FOREIGN KEY(alumno_id) REFERENCES alumnos(id)
        )
    """)

    con.commit()

finally:
    con.close()

print("Base de datos académica preparada correctamente.")
