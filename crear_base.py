import os
import sqlite3
import config

os.makedirs(os.path.dirname(config.RUTA_DB), exist_ok=True)
with sqlite3.connect(config.RUTA_DB) as con, open(
    os.path.join(config.BASE_DIR, "schema.sql"), encoding="utf-8"
) as f:
    con.executescript(f.read())
print("Base creada en", config.RUTA_DB)
