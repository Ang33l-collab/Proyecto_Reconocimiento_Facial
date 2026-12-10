# Control de acceso con reconocimiento facial

Detección con YuNet y reconocimiento con SFace (OpenCV), panel web con Flask.

## Instalación
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

## Primer uso
python crear_base.py        # crea la base de datos
python registrar_persona.py # da de alta a una persona
python registrar_rostro.py  # captura su rostro con la webcam
python panel.py             # abre http://127.0.0.1:PUERTO

## Cámara
Si no abre, cambia CAMARA_INDICE en config.py (normalmente 0).
En Debian, tu usuario debe estar en el grupo video.
