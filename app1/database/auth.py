# C:\Aquacore_Dash\app1\database\auth.py
import os
import secrets
import sqlite3

from werkzeug.security import generate_password_hash, check_password_hash

from database.db import DB_PATH

# Las contraseñas se guardan cifradas (hash). Nunca escribir contraseñas en el código:
# el admin inicial toma su clave de la variable de entorno AQUACORE_ADMIN_PASSWORD
# (archivo .env en el servidor, fuera de git).
_PREFIJOS_HASH = ("scrypt:", "pbkdf2:")


def _es_hash(valor: str) -> bool:
    return isinstance(valor, str) and valor.startswith(_PREFIJOS_HASH)


def _hash(password: str) -> str:
    return generate_password_hash(password)


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_usuarios():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    NOT NULL UNIQUE,
            password TEXT    NOT NULL,
            nombre   TEXT    NOT NULL DEFAULT '',
            rol      TEXT    NOT NULL DEFAULT 'operador',
            activo   INTEGER NOT NULL DEFAULT 1
        )
    """)
    cur = conn.execute("SELECT COUNT(*) FROM usuarios")
    if cur.fetchone()[0] == 0:
        password = os.environ.get("AQUACORE_ADMIN_PASSWORD", "").strip()
        generada = not password
        if generada:
            password = secrets.token_urlsafe(12)
        conn.execute(
            "INSERT INTO usuarios (username, password, nombre, rol) VALUES (?,?,?,?)",
            ("admin", _hash(password), "Administrador", "admin"),
        )
        if generada:
            # Solo se muestra una vez, en los logs del servidor (docker logs).
            print("[AquaCore] Usuario 'admin' creado con contraseña temporal: "
                  f"{password}  -> cámbiela o defina AQUACORE_ADMIN_PASSWORD.", flush=True)

    # Migración: cifrar contraseñas que aún estén en texto plano
    for row in conn.execute("SELECT id, password FROM usuarios").fetchall():
        if not _es_hash(row["password"]):
            conn.execute("UPDATE usuarios SET password=? WHERE id=?",
                         (_hash(row["password"]), row["id"]))
    conn.commit()
    conn.close()


def validar_login(username: str, password: str):
    if not username or not password:
        return None
    conn = get_connection()
    row = conn.execute("""
        SELECT id, username, nombre, rol, password
        FROM   usuarios
        WHERE  username = ?
          AND  activo   = 1
    """, (username.strip(),)).fetchone()
    conn.close()
    if row and _es_hash(row["password"]) and check_password_hash(row["password"], password):
        usuario = dict(row)
        usuario.pop("password")          # nunca enviar el hash al navegador
        return usuario
    return None


def cambiar_password(username: str, password_actual: str, password_nueva: str):
    if not validar_login(username, password_actual):
        return False, "Contraseña actual incorrecta"
    if len(password_nueva) < 4:
        return False, "La contraseña debe tener al menos 4 caracteres"
    conn = get_connection()
    conn.execute("UPDATE usuarios SET password=? WHERE username=?",
                 (_hash(password_nueva), username))
    conn.commit()
    conn.close()
    return True, "Contraseña actualizada correctamente"


def listar_usuarios():
    conn = get_connection()
    cur = conn.execute("SELECT id, username, nombre, rol, activo FROM usuarios ORDER BY id")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def crear_usuario(username: str, password: str, nombre: str, rol: str = "operador"):
    conn = get_connection()
    conn.execute("INSERT INTO usuarios (username, password, nombre, rol) VALUES (?,?,?,?)",
                 (username.strip(), _hash(password), nombre.strip(), rol))
    conn.commit()
    conn.close()


def actualizar_usuario(id_usr: int, nombre: str, password: str, rol: str, activo: int):
    conn = get_connection()
    if password:
        conn.execute("UPDATE usuarios SET nombre=?, password=?, rol=?, activo=? WHERE id=?",
                     (nombre, _hash(password), rol, activo, id_usr))
    else:
        conn.execute("UPDATE usuarios SET nombre=?, rol=?, activo=? WHERE id=?",
                     (nombre, rol, activo, id_usr))
    conn.commit()
    conn.close()