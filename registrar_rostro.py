import sys
import time
import cv2
import config
import facial_db
import camara


def main():
    facial_db.preparar_tablas()

    identificador = input("Identificador de la persona (ya registrada con registrar_persona.py): ").strip()
    persona = facial_db.buscar_persona(identificador)
    if persona is None:
        sys.exit("Ese identificador no existe. Primero ejecuta registrar_persona.py")
    persona_id, nombre, categoria, activo = persona
    print(f"Persona: {nombre} ({categoria})")

    if input("¿La persona dio su consentimiento para guardar su rostro? (s/n): ").strip().lower() != "s":
        sys.exit("Registro cancelado: se requiere consentimiento.")

    previos = facial_db.contar_embeddings(persona_id)
    if previos and input(f"Ya tiene {previos} capturas. ¿Reemplazarlas? (s/n): ").strip().lower() != "s":
        sys.exit("Sin cambios.")

    detector = cv2.FaceDetectorYN.create(config.MODELO_DETECTOR, "", (config.ANCHO, config.ALTO),
                                         config.UMBRAL_DETECCION, 0.3, 5000)
    reconocedor = cv2.FaceRecognizerSF.create(config.MODELO_RECONOCEDOR, "")

    cap, indice = camara.abrir_camara()
    if cap is None:
        sys.exit("No se encontró ninguna cámara. Revisa el hub, el cable y la alimentación.")
    print(f"Cámara abierta en el índice {indice}")

    print("\nMira a la cámara y mueve ligeramente la cabeza entre capturas.")
    for n in (3, 2, 1):
        print(n)
        time.sleep(1)

    vectores = []
    ultima = 0.0
    limite = time.time() + 60            # máximo 60 s para completar el registro

    while len(vectores) < config.CAPTURAS_REGISTRO and time.time() < limite:
        ok, frame = cap.read()
        if not ok:
            break
        if time.time() - ultima < 1.0:   # una captura por segundo
            continue

        alto, ancho = frame.shape[:2]
        detector.setInputSize((ancho, alto))
        _, caras = detector.detect(frame)
        if caras is None:
            continue
        if len(caras) > 1:
            print("Hay más de un rostro en la imagen; debe aparecer solo una persona.")
            ultima = time.time()
            continue

        cara = caras[0]
        ancho_cara, confianza = int(cara[2]), float(cara[-1])
        if ancho_cara < config.TAM_MIN_ROSTRO or confianza < config.CONFIANZA_REGISTRO:
            print(f"Rostro poco claro (ancho {ancho_cara}px, confianza {confianza:.2f}). Acércate o mejora la luz.")
            ultima = time.time()
            continue

        alineada = reconocedor.alignCrop(frame, cara)
        vectores.append(reconocedor.feature(alineada).copy())
        ultima = time.time()
        print(f"Captura {len(vectores)}/{config.CAPTURAS_REGISTRO} (ancho {ancho_cara}px, confianza {confianza:.2f})")

    cap.release()

    if len(vectores) < 3:
        sys.exit("No se lograron suficientes capturas. No se guardó nada.")

    facial_db.borrar_embeddings(persona_id)
    facial_db.guardar_embeddings(persona_id, vectores)
    print(f"\nListo: {len(vectores)} capturas guardadas para {nombre}. No se guardaron fotos, solo vectores.")


if __name__ == "__main__":
    main()
