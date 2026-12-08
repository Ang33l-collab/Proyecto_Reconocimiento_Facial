import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Base de datos
RUTA_DB = os.path.join(BASE_DIR, "database", "control_acceso.db")

# Modelos
MODELO_DETECTOR = os.path.join(BASE_DIR, "modelos", "face_detection_yunet_2023mar.onnx")
MODELO_RECONOCEDOR = os.path.join(BASE_DIR, "modelos", "face_recognition_sface_2021dec.onnx")

# Cámara
CAMARA_INDICE = 2
ANCHO = 640
ALTO = 480

# Detección y reconocimiento
UMBRAL_DETECCION = 0.6      # confianza mínima de YuNet
UMBRAL_SIMILITUD = 0.60
FRAMES_CONFIRMACION = 3     # coincidencias iguales requeridas...
VENTANA_FRAMES = 5          # ...dentro de los últimos N frames
CAPTURAS_REGISTRO = 15
TAM_MIN_ROSTRO = 80          # ancho mínimo del rostro (px) para aceptar una captura
CONFIANZA_REGISTRO = 0.9     # confianza mínima de YuNet al registrar

ENFRIAMIENTO_SEG = 10   # segundos antes de volver a registrar a la misma persona
TOP_K = 3                  # promedio de los K mejores vectores por persona
FRAMES_EXTERNO = 4         # frames necesarios para declarar EXTERNO
CONFIANZA_RECONOCER = 0.80 # confianza mínima de YuNet para intentar reconocer
