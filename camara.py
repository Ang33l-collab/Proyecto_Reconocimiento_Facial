import cv2
import config


def abrir_camara():
    """Devuelve (captura, indice) de la primera cámara que entregue imagen."""
    indices = [config.CAMARA_INDICE] + [i for i in range(12) if i != config.CAMARA_INDICE]
    for i in indices:
        cap = cv2.VideoCapture(i, cv2.CAP_V4L2)
        if cap.isOpened():
            ok, _ = cap.read()
            if ok:
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.ANCHO)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.ALTO)
                return cap, i
        cap.release()
    return None, None
