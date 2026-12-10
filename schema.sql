CREATE TABLE IF NOT EXISTS personas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    identificador TEXT UNIQUE NOT NULL,

    nombre TEXT NOT NULL,

    categoria TEXT NOT NULL
    CHECK (
        categoria IN (
            'ALUMNO',
            'MAESTRO',
            'ADMINISTRATIVO',
            'EMPLEADO'
        )
    ),

    rol_cargo TEXT,

    area TEXT,

    activo INTEGER DEFAULT 1,

    fecha_registro TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS accesos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    persona_id INTEGER NOT NULL,

    fecha TEXT NOT NULL,

    hora TEXT NOT NULL,

    evento TEXT DEFAULT 'ENTRADA',

    FOREIGN KEY(persona_id)
    REFERENCES personas(id)
);

CREATE TABLE IF NOT EXISTS embeddings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            persona_id INTEGER NOT NULL,
            vector BLOB NOT NULL,
            fecha_registro TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(persona_id) REFERENCES personas(id) ON DELETE CASCADE
        );

CREATE TABLE IF NOT EXISTS accesos_externos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            mejor_similitud REAL
        );

