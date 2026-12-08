import cv2, sys, time

MODELO = "modelos/face_detection_yunet_2023mar.onnx"
MOSTRAR = "--ver" in sys.argv   # úsalo solo si tienes pantalla conectada

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    sys.exit("No se pudo abrir la cámara")
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

ok, frame = cap.read()
if not ok:
    sys.exit("No se pudo leer un frame")
alto, ancho = frame.shape[:2]

detector = cv2.FaceDetectorYN.create(MODELO, "", (ancho, alto), 0.8, 0.3, 5000)

n, t0 = 0, time.time()
while True:
    ok, frame = cap.read()
    if not ok:
        break
    _, caras = detector.detect(frame)
    if caras is not None:
        for c in caras:
            x, y, w, h = c[:4].astype(int)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, f"{c[-1]:.2f}", (x, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    n += 1
    if MOSTRAR:
        cv2.imshow("YuNet", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    elif n >= 50:
        cv2.imwrite("prueba_deteccion.jpg", frame)
        break

cap.release()
print(f"Frames: {n} | FPS aprox: {n / (time.time() - t0):.1f}")
