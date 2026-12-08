import sqlite3
from datetime import datetime

DB = "database/asistencia.db"


def registrar_asistencia(alumno_id):

    ahora = datetime.now()

    fecha = ahora.strftime("%Y-%m-%d")
    hora = ahora.strftime("%H:%M:%S")

    conexion = sqlite3.connect(DB)
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id
        FROM asistencias
        WHERE alumno_id = ?
        AND fecha = ?
    """, (alumno_id, fecha))

    existe = cursor.fetchone()

    if existe:
        print("La asistencia de este alumno ya fue registrada hoy.")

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

        print("Asistencia registrada correctamente.")
        print("Fecha:", fecha)
        print("Hora:", hora)

    conexion.close()


if __name__ == "__main__":

    alumno = int(input("ID del alumno: "))
    registrar_asistencia(alumno)
