import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

RUTA_DB = os.path.join(
    BASE_DIR,
    "database",
    "asistencia.db"
)

print("\n===== REGISTRO ACADÉMICO DE ALUMNOS =====")

matricula = input(
    "Matrícula / número de control: "
).strip()

nombre = input("Nombre completo: ").strip()
carrera = input("Carrera: ").strip()
texto_semestre = input("Semestre (número): ").strip()

if not matricula or not nombre:
    raise SystemExit(
        "La matrícula y el nombre son obligatorios."
    )

try:
    semestre = (
        int(texto_semestre)
        if texto_semestre
        else None
    )

except ValueError:
    raise SystemExit(
        "El semestre debe ser un número entero."
    )

if not os.path.isfile(RUTA_DB):
    raise SystemExit(
        "Ejecuta primero: python3 database.py"
    )

con = sqlite3.connect(RUTA_DB)

try:
    con.execute("""
        INSERT INTO alumnos (
            matricula,
            nombre,
            carrera,
            semestre
        )
        VALUES (?, ?, ?, ?)
    """, (
        matricula,
        nombre,
        carrera,
        semestre
    ))

    con.commit()

    print(
        "Alumno registrado correctamente "
        "en asistencia.db."
    )

    print(
        "La matrícula debe coincidir con el "
        "identificador de registrar_persona.py."
    )

except sqlite3.IntegrityError:
    print(
        "Esta matrícula ya está registrada; "
        "no se sobrescribió."
    )

finally:
    con.close()
