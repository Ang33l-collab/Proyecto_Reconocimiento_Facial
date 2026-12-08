import sqlite3
from datetime import datetime

DB = "database/asistencia.db"


def conectar():
    return sqlite3.connect(DB)


def registrar_alumno():
    print("\n--- REGISTRAR ALUMNO ---")

    matricula = input("Matricula: ").strip()
    nombre = input("Nombre completo: ").strip()
    carrera = input("Carrera: ").strip()
    semestre = input("Semestre: ").strip()

    conexion = conectar()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            INSERT INTO alumnos
            (matricula, nombre, carrera, semestre)
            VALUES (?, ?, ?, ?)
        """, (matricula, nombre, carrera, semestre))

        conexion.commit()
        print("\nAlumno registrado correctamente.")

    except sqlite3.IntegrityError:
        print("\nERROR: La matricula ya esta registrada.")

    finally:
        conexion.close()


def listar_alumnos():
    print("\n--- ALUMNOS REGISTRADOS ---")

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id, matricula, nombre, carrera, semestre
        FROM alumnos
        ORDER BY nombre
    """)

    alumnos = cursor.fetchall()

    if not alumnos:
        print("No hay alumnos registrados.")
    else:
        for alumno in alumnos:
            print(
                f"ID: {alumno[0]} | "
                f"Matricula: {alumno[1]} | "
                f"Nombre: {alumno[2]} | "
                f"Carrera: {alumno[3]} | "
                f"Semestre: {alumno[4]}"
            )

    conexion.close()


def registrar_asistencia():
    print("\n--- REGISTRAR ASISTENCIA ---")

    alumno_id = input("ID del alumno: ").strip()

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT nombre FROM alumnos WHERE id = ?",
        (alumno_id,)
    )

    alumno = cursor.fetchone()

    if alumno is None:
        print("ERROR: El alumno no existe.")
        conexion.close()
        return

    ahora = datetime.now()

    fecha = ahora.strftime("%Y-%m-%d")
    hora = ahora.strftime("%H:%M:%S")

    cursor.execute("""
        SELECT id
        FROM asistencias
        WHERE alumno_id = ?
        AND fecha = ?
    """, (alumno_id, fecha))

    asistencia_existente = cursor.fetchone()

    if asistencia_existente:
        print(f"La asistencia de {alumno[0]} ya fue registrada hoy.")

    else:
        cursor.execute("""
            INSERT INTO asistencias
            (alumno_id, fecha, hora, estado)
            VALUES (?, ?, ?, ?)
        """, (
            alumno_id,
            fecha,
            hora,
            "Presente"
        ))

        conexion.commit()

        print("\nAsistencia registrada.")
        print("Alumno:", alumno[0])
        print("Fecha:", fecha)
        print("Hora:", hora)

    conexion.close()


def ver_asistencias():
    print("\n--- REGISTRO DE ASISTENCIAS ---")

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            alumnos.matricula,
            alumnos.nombre,
            asistencias.fecha,
            asistencias.hora,
            asistencias.estado
        FROM asistencias
        INNER JOIN alumnos
        ON asistencias.alumno_id = alumnos.id
        ORDER BY asistencias.fecha DESC,
                 asistencias.hora DESC
    """)

    registros = cursor.fetchall()

    if not registros:
        print("No hay asistencias registradas.")
    else:
        for registro in registros:
            print(
                f"{registro[0]} | "
                f"{registro[1]} | "
                f"{registro[2]} | "
                f"{registro[3]} | "
                f"{registro[4]}"
            )

    conexion.close()


while True:

    print("\n====================================")
    print(" SISTEMA DE CONTROL DE ASISTENCIA")
    print("====================================")
    print("1. Registrar alumno")
    print("2. Ver alumnos")
    print("3. Registrar asistencia")
    print("4. Ver asistencias")
    print("5. Salir")

    opcion = input("\nSelecciona una opcion: ")

    if opcion == "1":
        registrar_alumno()

    elif opcion == "2":
        listar_alumnos()

    elif opcion == "3":
        registrar_asistencia()

    elif opcion == "4":
        ver_asistencias()

    elif opcion == "5":
        print("\nSistema finalizado.")
        break

    else:
        print("\nOpcion no valida.")
