import sqlite3
import config
import facial_db

facial_db.preparar_tablas()
con = sqlite3.connect(config.RUTA_DB)

print("\n=== PERSONAS ===")
for f in con.execute("""
    SELECT p.id, p.identificador, p.nombre, p.categoria, p.rol_cargo, p.area,
           p.activo, p.fecha_registro, COUNT(e.id)
    FROM personas p LEFT JOIN embeddings e ON e.persona_id = p.id
    GROUP BY p.id ORDER BY p.id"""):
    print(f"id={f[0]} | {f[1]} | {f[2]} | {f[3]} | {f[4]} | {f[5]} | "
          f"activo={f[6]} | registro={f[7]} | vectores={f[8]}")

total = con.execute("SELECT COUNT(*) FROM accesos").fetchone()[0]
print(f"\n=== ACCESOS ({total} en total, se muestran los últimos 30) ===")
for f in con.execute("""
    SELECT a.id, a.fecha, a.hora, a.evento, p.nombre, p.categoria
    FROM accesos a JOIN personas p ON p.id = a.persona_id
    ORDER BY a.id DESC LIMIT 30"""):
    print(f"#{f[0]} | {f[1]} {f[2]} | {f[3]} | {f[4]} ({f[5]})")

total = con.execute("SELECT COUNT(*) FROM accesos_externos").fetchone()[0]
print(f"\n=== ACCESOS EXTERNOS ({total} en total, se muestran los últimos 30) ===")
for f in con.execute("""
    SELECT id, fecha, hora, mejor_similitud
    FROM accesos_externos ORDER BY id DESC LIMIT 30"""):
    print(f"#{f[0]} | {f[1]} {f[2]} | mejor similitud {f[3]:.2f}")

con.close()
