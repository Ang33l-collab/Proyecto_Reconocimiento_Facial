import os
import sqlite3
from config import RUTA_DB

CATEGORIAS = {
    "1": "ALUMNO",
    "2": "MAESTRO",
    "3": "ADMINISTRATIVO",
    "4": "EMPLEADO"
}

print("\n===== REGISTRO DE PERSONAS =====")

for opcion, categoria in CATEGORIAS.items():
    print(f"{opcion}. {categoria}")

opcion = input("Categoría: ").strip()

if opcion not in CATEGORIAS:
    raise SystemExit("Categoría no válida.")

identificador = input(
    "Matrícula / Número de empleado / ID: "
).strip()

nombre = input("Nombre completo: ").strip()
rol_cargo = input("Rol o cargo: ").strip()
area = input("Carrera / Departamento / Área: ").strip()

if not identificador or not nombre:
    raise SystemExit(
        "El identificador y el nombre son obligatorios."
    )

if not os.path.isfile(RUTA_DB):
    raise SystemExit(
        "Ejecuta primero: python3 database_acceso.py"
    )

con = sqlite3.connect(RUTA_DB)

try:
    con.execute("""
        INSERT INTO personas (
            identificador,
            nombre,
            categoria,
            rol_cargo,
            area
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        identificador,
        nombre,
        CATEGORIAS[opcion],
        rol_cargo,
        area
    ))

    con.commit()

    print("Persona registrada correctamente.")
    print(
        "IMPORTANTE: también debes registrar su rostro "
        "con registrar_rostro.py."
    )

except sqlite3.IntegrityError:
    print(
        "El identificador ya existe. "
        "No se modificó su registro."
    )

finally:
    con.close()
