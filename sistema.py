import sqlite3
import subprocess
import sys
from datetime import datetime

# ==========================================
# CONFIGURACION
# ==========================================

DB = "database/control_acceso.db"

# Tiempo en segundos antes de permitir
# otro registro de la misma persona.
TIEMPO_ESPERA = 60


# ==========================================
# CONEXION A BASE DE DATOS
# ==========================================

def conectar():
    return sqlite3.connect(DB)


# ==========================================
# VER PERSONAS REGISTRADAS
# ==========================================

def ver_personas():

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            id,
            identificador,
            nombre,
            categoria,
            rol_cargo,
            area
        FROM personas
        WHERE activo = 1
        ORDER BY nombre
    """)

    personas = cursor.fetchall()

    print("\n============================================================")
    print("                 PERSONAS REGISTRADAS")
    print("============================================================")

    if not personas:
        print("No hay personas registradas.")

    else:

        for persona in personas:

            print("ID:", persona[0])
            print("Identificador:", persona[1])
            print("Nombre:", persona[2])
            print("Categoria:", persona[3])
            print("Rol/Cargo:", persona[4])
            print("Area:", persona[5])
            print("------------------------------------------------------------")

    conexion.close()


# ==========================================
# REGISTRAR INGRESO
# ==========================================

def registrar_ingreso():

    print("\n============================================================")
    print("              SIMULACION DE RECONOCIMIENTO")
    print("============================================================")

    ver_personas()

    try:

        persona_id = int(
            input("\nIngrese el ID de la persona reconocida: ")
        )

    except ValueError:

        print("\nERROR: El ID debe ser un numero.")
        return

    conexion = conectar()
    cursor = conexion.cursor()

    # Buscar persona

    cursor.execute("""
        SELECT
            identificador,
            nombre,
            categoria,
            rol_cargo,
            area
        FROM personas
        WHERE id = ?
        AND activo = 1
    """, (persona_id,))

    persona = cursor.fetchone()

    if persona is None:

        print("\nERROR: Persona no encontrada.")

        conexion.close()

        return

    # Fecha y hora actuales

    ahora = datetime.now()

    fecha = ahora.strftime("%Y-%m-%d")
    hora = ahora.strftime("%H:%M:%S")

    # ==========================================
    # EVITAR REGISTROS DUPLICADOS
    # ==========================================

    cursor.execute("""
        SELECT fecha, hora
        FROM accesos
        WHERE persona_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (persona_id,))

    ultimo_acceso = cursor.fetchone()

    if ultimo_acceso:

        ultimo = datetime.strptime(
            ultimo_acceso[0] + " " + ultimo_acceso[1],
            "%Y-%m-%d %H:%M:%S"
        )

        segundos = (ahora - ultimo).total_seconds()

        if segundos < TIEMPO_ESPERA:

            faltan = int(TIEMPO_ESPERA - segundos)

            print("\n============================================================")
            print("                 INGRESO YA REGISTRADO")
            print("============================================================")
            print("Nombre:", persona[1])
            print("Categoria:", persona[2])
            print("Ultimo ingreso:", ultimo_acceso[1])
            print()
            print(
                "Debe esperar",
                faltan,
                "segundos antes de registrar"
            )
            print("nuevamente a esta persona.")
            print("============================================================")

            conexion.close()

            return

    # ==========================================
    # REGISTRAR ACCESO
    # ==========================================

    cursor.execute("""
        INSERT INTO accesos
        (
            persona_id,
            fecha,
            hora,
            evento
        )
        VALUES (?, ?, ?, ?)
    """,
    (
        persona_id,
        fecha,
        hora,
        "ENTRADA"
    ))

    conexion.commit()
    conexion.close()

    # ==========================================
    # MOSTRAR RESULTADO
    # ==========================================

    print("\n============================================================")
    print("                 PERSONA IDENTIFICADA")
    print("============================================================")

    print("Identificador:", persona[0])
    print("Nombre:", persona[1])
    print("Categoria:", persona[2])
    print("Rol/Cargo:", persona[3])
    print("Area:", persona[4])

    print("------------------------------------------------------------")

    print("Fecha de ingreso:", fecha)
    print("Hora de ingreso:", hora)

    print("------------------------------------------------------------")
    print("              INGRESO REGISTRADO")
    print("============================================================")


# ==========================================
# HISTORIAL DE INGRESOS
# ==========================================

def historial():

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            accesos.id,
            personas.identificador,
            personas.nombre,
            personas.categoria,
            personas.rol_cargo,
            personas.area,
            accesos.fecha,
            accesos.hora,
            accesos.evento

        FROM accesos

        INNER JOIN personas
        ON accesos.persona_id = personas.id

        ORDER BY
            accesos.fecha DESC,
            accesos.hora DESC
    """)

    registros = cursor.fetchall()

    print("\n==========================================================================")
    print("                       HISTORIAL DE INGRESOS")
    print("==========================================================================")

    if not registros:

        print("No hay ingresos registrados.")

    else:

        for registro in registros:

            print("Registro:", registro[0])
            print("Identificador:", registro[1])
            print("Nombre:", registro[2])
            print("Categoria:", registro[3])
            print("Rol/Cargo:", registro[4])
            print("Area:", registro[5])
            print("Fecha:", registro[6])
            print("Hora:", registro[7])
            print("Evento:", registro[8])

            print("--------------------------------------------------------------------------")

    conexion.close()


# ==========================================
# INGRESOS DEL DIA
# ==========================================

def ingresos_hoy():

    hoy = datetime.now().strftime("%Y-%m-%d")

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            personas.identificador,
            personas.nombre,
            personas.categoria,
            personas.rol_cargo,
            personas.area,
            accesos.hora

        FROM accesos

        INNER JOIN personas
        ON accesos.persona_id = personas.id

        WHERE accesos.fecha = ?

        ORDER BY accesos.hora DESC
    """, (hoy,))

    registros = cursor.fetchall()

    print("\n==========================================================================")
    print("                          INGRESOS DE HOY")
    print("==========================================================================")
    print("Fecha:", hoy)
    print("--------------------------------------------------------------------------")

    if not registros:

        print("No existen ingresos registrados hoy.")

    else:

        for registro in registros:

            print("Hora:", registro[5])
            print("Identificador:", registro[0])
            print("Nombre:", registro[1])
            print("Categoria:", registro[2])
            print("Rol/Cargo:", registro[3])
            print("Area:", registro[4])

            print("--------------------------------------------------------------------------")

    conexion.close()


# ==========================================
# BUSCAR PERSONA
# ==========================================

def buscar_persona():

    texto = input(
        "\nIngrese nombre o identificador: "
    ).strip()

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            id,
            identificador,
            nombre,
            categoria,
            rol_cargo,
            area

        FROM personas

        WHERE
            nombre LIKE ?
        OR
            identificador LIKE ?

        ORDER BY nombre
    """,
    (
        "%" + texto + "%",
        "%" + texto + "%"
    ))

    resultados = cursor.fetchall()

    print("\n============================================================")
    print("                 RESULTADOS DE BUSQUEDA")
    print("============================================================")

    if not resultados:

        print("No se encontraron personas.")

    else:

        for persona in resultados:

            print("ID:", persona[0])
            print("Identificador:", persona[1])
            print("Nombre:", persona[2])
            print("Categoria:", persona[3])
            print("Rol/Cargo:", persona[4])
            print("Area:", persona[5])

            print("------------------------------------------------------------")

    conexion.close()


# ==========================================
# HISTORIAL DE UNA PERSONA
# ==========================================

def historial_persona():

    ver_personas()

    try:

        persona_id = int(
            input("\nIngrese el ID de la persona: ")
        )

    except ValueError:

        print("ID no valido.")
        return

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            nombre,
            categoria,
            rol_cargo,
            area

        FROM personas

        WHERE id = ?
    """, (persona_id,))

    persona = cursor.fetchone()

    if persona is None:

        print("\nPersona no encontrada.")

        conexion.close()

        return

    cursor.execute("""
        SELECT
            fecha,
            hora,
            evento

        FROM accesos

        WHERE persona_id = ?

        ORDER BY
            fecha DESC,
            hora DESC
    """, (persona_id,))

    registros = cursor.fetchall()

    print("\n============================================================")
    print("              HISTORIAL DE LA PERSONA")
    print("============================================================")

    print("Nombre:", persona[0])
    print("Categoria:", persona[1])
    print("Rol/Cargo:", persona[2])
    print("Area:", persona[3])

    print("------------------------------------------------------------")

    if not registros:

        print("Esta persona no tiene ingresos registrados.")

    else:

        for registro in registros:

            print(
                "Fecha:",
                registro[0],
                "| Hora:",
                registro[1],
                "|",
                registro[2]
            )

    conexion.close()


# ==========================================
# CONTAR INGRESOS DE HOY
# ==========================================

def resumen_hoy():

    hoy = datetime.now().strftime("%Y-%m-%d")

    conexion = conectar()
    cursor = conexion.cursor()

    print("\n============================================================")
    print("                 RESUMEN DE INGRESOS")
    print("============================================================")

    print("Fecha:", hoy)
    print()

    categorias = [
        "ALUMNO",
        "MAESTRO",
        "ADMINISTRATIVO",
        "EMPLEADO"
    ]

    total_general = 0

    for categoria in categorias:

        cursor.execute("""
            SELECT COUNT(*)

            FROM accesos

            INNER JOIN personas
            ON accesos.persona_id = personas.id

            WHERE accesos.fecha = ?
            AND personas.categoria = ?
        """,
        (
            hoy,
            categoria
        ))

        cantidad = cursor.fetchone()[0]

        total_general += cantidad

        print(
            categoria,
            ":",
            cantidad,
            "ingresos"
        )

    print("------------------------------------------------------------")
    print("TOTAL DE INGRESOS:", total_general)
    print("============================================================")

    conexion.close()


# ==========================================
# REGISTRAR PERSONA
# ==========================================

def nueva_persona():

    print("\nAbriendo registro de personas...\n")

    subprocess.run([
        sys.executable,
        "registrar_persona.py"
    ])


# ==========================================
# MENU PRINCIPAL
# ==========================================

def menu():

    while True:

        print("""
================================================================
             SISTEMA DE CONTROL DE ACCESO ESCOLAR
================================================================

1. Ver personas registradas

2. Registrar ingreso
   (Simulacion del reconocimiento facial)

3. Ver historial completo de ingresos

4. Ver ingresos de hoy

5. Registrar nueva persona

6. Buscar persona

7. Ver historial de una persona

8. Ver resumen de ingresos de hoy

9. Salir

================================================================
""")

        opcion = input(
            "Seleccione una opcion: "
        ).strip()

        if opcion == "1":

            ver_personas()

        elif opcion == "2":

            registrar_ingreso()

        elif opcion == "3":

            historial()

        elif opcion == "4":

            ingresos_hoy()

        elif opcion == "5":

            nueva_persona()

        elif opcion == "6":

            buscar_persona()

        elif opcion == "7":

            historial_persona()

        elif opcion == "8":

            resumen_hoy()

        elif opcion == "9":

            print("\n========================================")
            print("       SISTEMA FINALIZADO")
            print("========================================\n")

            break

        else:

            print("\nERROR: Opcion no valida.")


# ==========================================
# INICIAR PROGRAMA
# ==========================================

if __name__ == "__main__":

    menu()
