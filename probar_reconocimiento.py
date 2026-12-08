import cv2, sys, numpy as np

DET = "modelos/face_detection_yunet_2023mar.onnx"
REC = "modelos/face_recognition_sface_2021dec.onnx"

if len(sys.argv) != 3:
    sys.exit("Uso: python probar_reconocimiento.py foto1.jpg foto2.jpg")

detector = cv2.FaceDetectorYN.create(DET, "", (320, 320), 0.6, 0.3, 5000)
reconocedor = cv2.FaceRecognizerSF.create(REC, "")

def embedding(ruta):
    original = cv2.imread(ruta)
    if original is None:
        sys.exit(f"No se pudo leer {ruta}")
    for lado in (640, 320):                       # prueba dos tamaños
        esc = min(1.0, lado / max(original.shape[:2]))
        img = original if esc >= 1 else cv2.resize(
            original, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA)
        detector.setInputSize((img.shape[1], img.shape[0]))
        _, caras = detector.detect(img)
        if caras is not None:
            break
    else:
        sys.exit(f"No se detectó rostro en {ruta}")
    cara = caras[np.argmax(caras[:, -1])]         # la de mayor confianza
    alineada = reconocedor.alignCrop(img, cara)
    return reconocedor.feature(alineada)

f1, f2 = embedding(sys.argv[1]), embedding(sys.argv[2])
sim = reconocedor.match(f1, f2, cv2.FaceRecognizerSF_FR_COSINE)
print(f"Similitud coseno: {sim:.3f}  (referencia de OpenCV: >= 0.363 = misma persona)")
