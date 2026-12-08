import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_DB = os.path.join(BASE_DIR, "database", "control_acceso.db")
os.makedirs(os.path.dirname(RUTA_DB), exist_ok=True)

con = sqlite3.connect(RUTA_DB)

try:
    con.execute("PRAGMA foreign_keys = ON")

    con.execute("""
        CREATE TABLE IF NOT EXISTS personas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            identificador TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL CHECK (categoria IN (
                'ALUMNO',
                'MAESTRO',
                'ADMINISTRATIVO',
                'EMPLEADO'
            )),
            rol_cargo TEXT,
            area TEXT,
            activo INTEGER DEFAULT 1,
            fecha_registro TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS accesos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            persona_id INTEGER NOT NULL,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            evento TEXT DEFAULT 'ENTRADA',
            FOREIGN KEY(persona_id) REFERENCES personas(id)
        )
    """)

    con.commit()

finally:
    con.close()

print("Base de datos de control de acceso preparada correctamente.")
