import sys
import time
import threading
import unicodedata

from collections import Counter, deque

import cv2
import numpy as np

from flask import Flask, Response, jsonify

import config
import facial_db
import camara


PUERTO = 5001

app = Flask(__name__)

candado = threading.Lock()

estado = {
    "jpeg": None,
    "identificacion": {
        "tipo": "ESPERANDO"
    }
}


PAGINA = r"""<!doctype html>
<html lang="es">

<head>
    <meta charset="utf-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1">

    <title>Control de acceso facial</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            font-family: Arial, sans-serif;
            margin: 0;
            background: #10151d;
            color: #f2f4f8;
        }

        header {
            padding: 17px 22px;
            background: #192231;
            border-bottom: 1px solid #354253;
        }

        header span {
            color: #9faec1;
            font-size: 14px;
        }

        main {
            display: grid;
            grid-template-columns:
                minmax(310px, 1.1fr)
                minmax(320px, .9fr);

            gap: 20px;
            padding: 20px;
            max-width: 1500px;
            margin: auto;
        }

        section {
            min-width: 0;
        }

        h2 {
            margin: 0 0 14px;
            font-size: 21px;
        }

        .card {
            background: #1a2533;
            border: 1px solid #354253;
            border-radius: 12px;
            padding: 18px;
            margin-bottom: 20px;
        }

        .video {
            display: block;
            width: 100%;
            border-radius: 9px;
            background: #080b10;
            border: 1px solid #354253;
        }

        .estado {
            display: inline-block;
            padding: 7px 11px;
            border-radius: 30px;
            font-size: 12px;
            font-weight: bold;
            background: #354253;
        }

        .estado.ok {
            background: #14532d;
            color: #b7ffcd;
        }

        .estado.ext {
            background: #651e26;
            color: #ffd0d0;
        }

        .perfil {
            display: flex;
            align-items: center;
            gap: 16px;
            margin: 20px 0;
        }

        .avatar {
            height: 82px;
            width: 82px;
            flex: 0 0 82px;
            border-radius: 10px;
            display: grid;
            place-items: center;
            background: #34455a;
            font-size: 25px;
            font-weight: bold;
        }

        #nombre {
            font-size: 21px;
            font-weight: bold;
            overflow-wrap: anywhere;
        }

        #categoria {
            color: #a5b3c6;
            margin-top: 7px;
            font-size: 14px;
        }

        .datos {
            display: grid;
            grid-template-columns: repeat(2, minmax(0,1fr));
            gap: 10px;
        }

        .dato {
            background: #253448;
            border-radius: 8px;
            padding: 12px;
            min-width: 0;
        }

        .etiqueta {
            font-size: 12px;
            color: #b0bfd2;
            margin-bottom: 6px;
        }

        .valor {
            font-size: 14px;
            overflow-wrap: anywhere;
        }

        .mensaje {
            margin-top: 14px;
            padding: 12px;
            background: #263549;
            border-radius: 8px;
            font-size: 13px;
            line-height: 1.5;
        }

        .mensaje.alerta {
            background: #4d222b;
            color: #ffe1e1;
        }

        .tabla {
            overflow-x: auto;
        }

        table {
            border-collapse: collapse;
            width: 100%;
        }

        th, td {
            padding: 9px;
            border-bottom: 1px solid #354253;
            text-align: left;
            font-size: 13px;
        }

        th {
            color: #b0bfd2;
        }

        @media(max-width:850px) {
            main {
                grid-template-columns: 1fr;
                padding: 12px;
            }
        }

        @media(max-width:450px) {
            .datos {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>

<body>

<header>
    <strong>Control de acceso facial</strong>
    <span>· Arduino UNO Q</span>
</header>

<main>

    <section>
        <div class="card">
            <h2>Cámara en tiempo real</h2>

            <img
                class="video"
                src="/video"
                alt="Cámara de reconocimiento facial">
        </div>
    </section>

    <section>

        <div class="card">

            <h2>Información de la persona</h2>

            <span class="estado" id="estado">
                ESPERANDO
            </span>

            <div class="perfil">

                <div class="avatar" id="avatar">?</div>

                <div>
                    <div id="nombre">
                        Esperando identificación
                    </div>

                    <div id="categoria">
                        Acércate a la cámara
                    </div>
                </div>

            </div>

            <div class="datos" id="datos"></div>

            <div class="mensaje" id="mensaje">
                La ficha aparecerá cuando se reconozca un rostro.
            </div>

        </div>

        <div class="card">

            <h2>Accesos recientes</h2>

            <div class="tabla">
                <table id="tabla-accesos"></table>
            </div>

            <h2 style="margin-top:24px">
                Externos detectados
            </h2>

            <div class="tabla">
                <table id="tabla-externos"></table>
            </div>

        </div>

    </section>

</main>


<script>

const nodo = (id) => document.getElementById(id);


function campo(etiqueta, valor) {

    if (
        valor === null ||
        valor === undefined ||
        valor === ''
    ) {
        return;
    }

    const caja = document.createElement('div');
    caja.className = 'dato';

    const k = document.createElement('div');
    k.className = 'etiqueta';
    k.textContent = etiqueta;

    const v = document.createElement('div');
    v.className = 'valor';
    v.textContent = String(valor);

    caja.append(k, v);

    nodo('datos').append(caja);
}


function pintarPersona(evento) {

    const tipo = evento.tipo || 'ESPERANDO';

    const badge = nodo('estado');
    const mensaje = nodo('mensaje');

    nodo('datos').replaceChildren();

    badge.className = 'estado';
    mensaje.className = 'mensaje';


    if (tipo === 'ESPERANDO') {

        badge.textContent = 'ESPERANDO';

        nodo('nombre').textContent =
            'Esperando identificación';

        nodo('categoria').textContent =
            'Acércate a la cámara';

        nodo('avatar').textContent = '?';

        mensaje.textContent =
            'La ficha aparecerá cuando se reconozca un rostro.';

        return;
    }


    if (tipo === 'EXTERNO') {

        badge.classList.add('ext');

        badge.textContent = 'EXTERNO';

        nodo('nombre').textContent =
            'Persona no registrada';

        nodo('categoria').textContent =
            'Rostro desconocido';

        nodo('avatar').textContent = '!';

        mensaje.classList.add('alerta');

        mensaje.textContent =
            'No se encontró una coincidencia con las personas autorizadas.';

        return;
    }


    if (tipo !== 'RECONOCIDO' || !evento.persona) {
        return;
    }


    const p = evento.persona;

    badge.classList.add('ok');
    badge.textContent = 'RECONOCIDO';

    nodo('nombre').textContent =
        p.nombre || 'Sin nombre';

    nodo('categoria').textContent =
        p.categoria || 'Sin categoría';

    nodo('avatar').textContent =
        (p.nombre || '?')
            .trim()
            .split(/\s+/)
            .slice(0, 2)
            .map(x => x.charAt(0).toUpperCase())
            .join('');


    if (p.categoria === 'ALUMNO') {

        campo(
            'Número de control / matrícula',
            p.identificador
        );

        campo(
            'Carrera',
            p.carrera || p.area
        );

        campo(
            'Semestre',
            p.semestre
        );

        campo(
            'Rol / cargo',
            p.rol_cargo
        );

    } else {

        campo(
            'Número de empleado / identificador',
            p.identificador
        );

        campo(
            'Cargo',
            p.rol_cargo
        );

        campo(
            'Departamento / área',
            p.area
        );
    }


    campo(
        'Estado del registro',
        p.activo ? 'Activo' : 'Inactivo'
    );

    campo(
        'Hora de reconocimiento',
        evento.hora
    );


    if (
        p.categoria === 'ALUMNO' &&
        !p.datos_academicos
    ) {

        mensaje.classList.add('alerta');

        mensaje.textContent =
            'Reconocido. Los datos académicos adicionales ' +
            'no están en asistencia.db. Comprueba que la ' +
            'matrícula coincida en ambas bases de datos.';

    } else {

        mensaje.textContent =
            'Identidad reconocida. Datos cargados correctamente.';
    }
}


function construirTabla(id, encabezados, filas, claves) {

    const tabla = nodo(id);

    tabla.replaceChildren();

    const trCab = document.createElement('tr');

    encabezados.forEach(x => {

        const th = document.createElement('th');

        th.textContent = x;

        trCab.append(th);
    });

    tabla.append(trCab);


    (filas || []).forEach(fila => {

        const tr = document.createElement('tr');

        claves.forEach(clave => {

            const td = document.createElement('td');

            const valor = fila[clave];

            td.textContent =
                valor == null ? '' : String(valor);

            tr.append(td);
        });

        tabla.append(tr);
    });
}


async function cargarPersona() {

    try {

        const respuesta = await fetch(
            '/api/persona_actual',
            {cache:'no-store'}
        );

        if (!respuesta.ok) {
            throw Error(respuesta.status);
        }

        pintarPersona(await respuesta.json());

    } catch (error) {

        console.error(
            'No se pudo consultar persona actual:',
            error
        );
    }
}


async function cargarAccesos() {

    try {

        const respuesta = await fetch(
            '/api/accesos',
            {cache:'no-store'}
        );

        if (!respuesta.ok) {
            throw Error(respuesta.status);
        }

        const datos = await respuesta.json();

        construirTabla(
            'tabla-accesos',
            ['Fecha', 'Hora', 'Persona', 'Categoría'],
            datos.accesos,
            ['fecha', 'hora', 'nombre', 'categoria']
        );

        construirTabla(
            'tabla-externos',
            ['Fecha', 'Hora', 'Similitud'],
            datos.externos,
            ['fecha', 'hora', 'similitud']
        );

    } catch (error) {

        console.error(
            'No se pudo consultar accesos:',
            error
        );
    }
}


cargarPersona();
cargarAccesos();

setInterval(cargarPersona, 1000);
setInterval(cargarAccesos, 3000);

</script>

</body>
</html>"""


def notificar(resultado, categoria, nombre):
    """
    Enlace opcional con MCU, LEDs, pantalla o buzzer.
    """
    pass


def sin_acentos(texto):
    return (
        unicodedata.normalize('NFKD', texto)
        .encode('ascii', 'ignore')
        .decode()
    )


def poner_estado(tipo, persona_id=None, similitud=None):
    """
    Actualiza la ficha de identificación.
    Consulta la base solamente si cambia la identidad.
    """

    with candado:
        actual = estado['identificacion']

        if (
            actual.get('tipo') == tipo
            and (actual.get('persona') or {}).get('id') == persona_id
        ):
            return

    persona = None

    if tipo == 'RECONOCIDO':

        persona = facial_db.obtener_persona_completa(
            persona_id
        )

        if persona is None:
            tipo = 'EXTERNO'

    nuevo = {
        'tipo': tipo,
        'persona': persona,
        'hora': time.strftime('%H:%M:%S'),
        'similitud': (
            round(float(similitud), 3)
            if similitud is not None
            else None
        )
    }

    with candado:
        estado['identificacion'] = nuevo


def bucle(cap, matriz, info):

    filas_por_persona = {}
    datos = {}

    for indice, (pid, nombre, categoria) in enumerate(info):

        filas_por_persona.setdefault(
            pid, []
        ).append(indice)

        datos[pid] = (nombre, categoria)

    filas_por_persona = {
        pid: np.asarray(filas, dtype=np.int64)
        for pid, filas in filas_por_persona.items()
    }

    detector = cv2.FaceDetectorYN.create(
        config.MODELO_DETECTOR,
        '',
        (config.ANCHO, config.ALTO),
        config.UMBRAL_DETECCION,
        0.3,
        5000
    )

    reconocedor = cv2.FaceRecognizerSF.create(
        config.MODELO_RECONOCEDOR,
        ''
    )

    ventana = deque(
        maxlen=config.VENTANA_FRAMES
    )

    ultimo_aviso = {}

    ultimo_rostro = time.monotonic()


    while True:

        ok, frame = cap.read()

        if not ok:

            if time.monotonic() - ultimo_rostro > 3:
                poner_estado('ESPERANDO')

            time.sleep(0.3)
            continue

        alto, ancho = frame.shape[:2]

        detector.setInputSize((ancho, alto))

        _, caras = detector.detect(frame)


        if caras is None or len(caras) == 0:

            ventana.clear()

            if time.monotonic() - ultimo_rostro > 3:
                poner_estado('ESPERANDO')

        else:

            ultimo_rostro = time.monotonic()

            cara = max(
                caras,
                key=lambda c: c[2] * c[3]
            )

            x, y, w, h = cara[:4].astype(int)

            texto = 'Acercate'
            color = (0, 200, 255)


            if (
                cara[2] < config.TAM_MIN_ROSTRO
                or cara[-1] < config.CONFIANZA_RECONOCER
            ):

                ventana.clear()

            else:

                rostro = reconocedor.alignCrop(
                    frame,
                    cara
                )

                vector = reconocedor.feature(
                    rostro
                ).reshape(-1)

                norma = float(
                    np.linalg.norm(vector)
                )


                if norma <= 0:

                    ventana.clear()
                    texto = 'Intenta de nuevo'

                else:

                    vector = vector / norma

                    similitudes = matriz @ vector

                    puntajes = {
                        pid: float(
                            np.sort(
                                similitudes[filas]
                            )[-config.TOP_K:].mean()
                        )

                        for pid, filas
                        in filas_por_persona.items()
                    }

                    mejor_pid = max(
                        puntajes,
                        key=puntajes.get
                    )

                    mejor = puntajes[mejor_pid]

                    pid_actual = (
                        mejor_pid
                        if mejor >= config.UMBRAL_SIMILITUD
                        else None
                    )

                    ventana.append(
                        (pid_actual, mejor)
                    )


                    if pid_actual is None:

                        texto = f'EXTERNO ({mejor:.2f})'
                        color = (0, 0, 255)

                    else:

                        nombre, categoria = datos[
                            pid_actual
                        ]

                        texto = sin_acentos(
                            f'{nombre} - {categoria} '
                            f'({mejor:.2f})'
                        )

                        color = (0, 200, 0)


                    ganador, veces = Counter(
                        pid for pid, _ in ventana
                    ).most_common(1)[0]

                    minimo = (
                        config.FRAMES_EXTERNO
                        if ganador is None
                        else config.FRAMES_CONFIRMACION
                    )


                    if veces >= minimo:

                        similitud_media = sum(
                            sim
                            for pid, sim in ventana
                            if pid == ganador
                        ) / veces

                        tipo = (
                            'EXTERNO'
                            if ganador is None
                            else 'RECONOCIDO'
                        )

                        poner_estado(
                            tipo,
                            ganador,
                            similitud_media
                        )

                        clave = (
                            ganador
                            if ganador is not None
                            else 'EXTERNO'
                        )

                        ahora = time.monotonic()

                        if (
                            ahora - ultimo_aviso.get(
                                clave, -1e12
                            )
                            >= config.ENFRIAMIENTO_SEG
                        ):

                            ultimo_aviso[clave] = ahora

                            hora = time.strftime(
                                '%H:%M:%S'
                            )


                            if ganador is None:

                                print(
                                    f'[{hora}] EXTERNO '
                                    f'({similitud_media:.2f})'
                                )

                                facial_db.registrar_externo(
                                    similitud_media
                                )

                                notificar(
                                    'EXTERNO',
                                    None,
                                    None
                                )

                            else:

                                nombre_g, categoria_g = datos[
                                    ganador
                                ]

                                print(
                                    f'[{hora}] {categoria_g}: '
                                    f'{nombre_g} '
                                    f'({similitud_media:.2f})'
                                )

                                facial_db.registrar_acceso(
                                    ganador
                                )

                                notificar(
                                    'RECONOCIDO',
                                    categoria_g,
                                    nombre_g
                                )

                        ventana.clear()


            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                color,
                2
            )

            cv2.putText(
                frame,
                texto,
                (x, max(20, y - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )


        ok_jpeg, buffer = cv2.imencode(
            '.jpg',
            frame,
            [cv2.IMWRITE_JPEG_QUALITY, 70]
        )

        if ok_jpeg:

            with candado:
                estado['jpeg'] = buffer.tobytes()


def generar_video():

    while True:

        with candado:
            jpeg = estado['jpeg']

        if jpeg is not None:

            yield (
                b'--frame\r\n'
                b'Content-Type: image/jpeg\r\n\r\n'
                + jpeg
                + b'\r\n'
            )

        time.sleep(0.05)


@app.route('/')
def inicio():
    return PAGINA


@app.route('/video')
def video():

    return Response(
        generar_video(),
        mimetype=(
            'multipart/x-mixed-replace; boundary=frame'
        )
    )


@app.route('/api/persona_actual')
def api_persona_actual():

    with candado:
        respuesta = dict(
            estado['identificacion']
        )

    return jsonify(respuesta)


@app.route('/api/accesos')
def api_accesos():

    con = facial_db.conectar()

    try:

        accesos = [
            {
                'fecha': f,
                'hora': h,
                'nombre': n,
                'categoria': c
            }

            for f, h, n, c in con.execute("""
                SELECT
                    a.fecha,
                    a.hora,
                    p.nombre,
                    p.categoria
                FROM accesos a
                JOIN personas p
                    ON p.id = a.persona_id
                ORDER BY a.id DESC
                LIMIT 15
            """)
        ]

        externos = [
            {
                'fecha': f,
                'hora': h,
                'similitud': float(s or 0)
            }

            for f, h, s in con.execute("""
                SELECT
                    fecha,
                    hora,
                    mejor_similitud
                FROM accesos_externos
                ORDER BY id DESC
                LIMIT 15
            """)
        ]

    finally:
        con.close()

    return jsonify(
        accesos=accesos,
        externos=externos
    )


def main():

    facial_db.preparar_tablas()

    matriz, info = facial_db.cargar_embeddings()

    if not info:
        sys.exit(
            'No hay rostros registrados. '
            'Ejecuta registrar_rostro.py primero.'
        )

    cap, indice = camara.abrir_camara()

    if cap is None:
        sys.exit(
            'No se encontró ninguna cámara.'
        )

    print(
        f'Cámara abierta en índice {indice}.'
    )

    threading.Thread(
        target=bucle,
        args=(cap, matriz, info),
        daemon=True
    ).start()

    host = (
        '0.0.0.0'
        if '--red' in sys.argv
        else '127.0.0.1'
    )

    print(
        f'Panel disponible en http://{host}:{PUERTO}'
    )

    app.run(
        host=host,
        port=PUERTO,
        threaded=True,
        use_reloader=False
    )


if __name__ == '__main__':
    main()
