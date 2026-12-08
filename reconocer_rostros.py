import sys
import time
from collections import Counter, deque
import numpy as np
import cv2
import config
import facial_db
import camara

DEBUG = "--debug" in sys.argv


def notificar(resultado, categoria, nombre):
    """Punto de enlace con el MCU (Bridge): LEDs, pantalla y buzzer. Por ahora no hace nada."""
    pass


def main():
    facial_db.preparar_tablas()
    matriz, info = facial_db.cargar_embeddings()
    if len(info) == 0:
        sys.exit("No hay rostros registrados. Ejecuta registrar_rostro.py primero.")

    filas_por_persona = {}
    datos = {}
    for fila, (pid, nombre, categoria) in enumerate(info):
        filas_por_persona.setdefault(pid, []).append(fila)
        datos[pid] = (nombre, categoria)
    filas_por_persona = {pid: np.array(f) for pid, f in filas_por_persona.items()}
    print(f"{len(info)} vectores de {len(datos)} persona(s) cargados.")

    detector = cv2.FaceDetectorYN.create(config.MODELO_DETECTOR, "", (config.ANCHO, config.ALTO),
                                         config.UMBRAL_DETECCION, 0.3, 5000)
    reconocedor = cv2.FaceRecognizerSF.create(config.MODELO_RECONOCEDOR, "")

    cap, indice = camara.abrir_camara()
    if cap is None:
        sys.exit("No se encontró ninguna cámara. Revisa el hub, el cable y la alimentación.")
    print(f"Cámara abierta en el índice {indice}. Reconociendo... (Ctrl+C para salir)")

    ventana = deque(maxlen=config.VENTANA_FRAMES)
    ultimo_aviso = {}

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("Se perdió la señal de la cámara.")
                break

            alto, ancho = frame.shape[:2]
            detector.setInputSize((ancho, alto))
            _, caras = detector.detect(frame)
            if caras is None:
                ventana.clear()
                continue

            cara = max(caras, key=lambda c: c[2] * c[3])      # el rostro más grande (más cercano)
            if cara[2] < config.TAM_MIN_ROSTRO or cara[-1] < config.CONFIANZA_RECONOCER:
                ventana.clear()
                continue

            alineada = reconocedor.alignCrop(frame, cara)
            q = reconocedor.feature(alineada).reshape(-1)
            q = q / np.linalg.norm(q)
            sims = matriz @ q

            puntajes = {}
            for pid, filas in filas_por_persona.items():
                mejores = np.sort(sims[filas])[-config.TOP_K:]
                puntajes[pid] = float(mejores.mean())
            mejor_pid = max(puntajes, key=puntajes.get)
            mejor = puntajes[mejor_pid]

            persona_id = mejor_pid if mejor >= config.UMBRAL_SIMILITUD else None
            ventana.append((persona_id, mejor))
            if DEBUG:
                etiqueta = datos[mejor_pid][0] if persona_id else "EXTERNO"
                print(f"mejor similitud {mejor:.3f} -> {etiqueta}")

            ganador, veces = Counter(p for p, _ in ventana).most_common(1)[0]
            necesarias = config.FRAMES_EXTERNO if ganador is None else config.FRAMES_CONFIRMACION
            if veces < necesarias:
                continue

            clave = ganador if ganador is not None else "EXTERNO"
            if time.time() - ultimo_aviso.get(clave, 0) < config.ENFRIAMIENTO_SEG:
                continue
            ultimo_aviso[clave] = time.time()

            sim_media = sum(s for p, s in ventana if p == ganador) / veces
            hora = time.strftime("%H:%M:%S")
            if ganador is None:
                print(f"[{hora}] EXTERNO: no reconocido (mejor similitud {sim_media:.2f})")
                facial_db.registrar_externo(sim_media)
                notificar("EXTERNO", None, None)
            else:
                nombre, categoria = datos[ganador]
                print(f"[{hora}] {categoria}: {nombre} (similitud {sim_media:.2f})")
                facial_db.registrar_acceso(ganador)
                notificar("RECONOCIDO", categoria, nombre)
            ventana.clear()
    except KeyboardInterrupt:
        print("\nFinalizado.")
    finally:
        cap.release()


if __name__ == "__main__":
    main()
