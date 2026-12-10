import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Base de datos
DIR_DB = os.path.join(BASE_DIR, "database")
os.makedirs(DIR_DB, exist_ok=True)          # <-- crea la carpeta si no existe
RUTA_DB = os.path.join(DIR_DB, "control_acceso.db")

# Modelos
MODELO_DETECTOR = os.path.join(BASE_DIR, "modelos", "face_detection_yunet_2023mar.onnx")
MODELO_RECONOCEDOR = os.path.join(BASE_DIR, "modelos", "face_recognition_sface_2021dec.onnx")

# Cámara (la integrada de la laptop suele ser el índice 0)
CAMARA_INDICE = 0                            # <-- antes era 2
ANCHO = 640
ALTO = 480

# Detección y reconocimiento
UMBRAL_DETECCION = 0.6
UMBRAL_SIMILITUD = 0.60
FRAMES_CONFIRMACION = 3
VENTANA_FRAMES = 5
CAPTURAS_REGISTRO = 15
TAM_MIN_ROSTRO = 80
CONFIANZA_REGISTRO = 0.9

ENFRIAMIENTO_SEG = 10
TOP_K = 3
FRAMES_EXTERNO = 4
CONFIANZA_RECONOCER = 0.80
