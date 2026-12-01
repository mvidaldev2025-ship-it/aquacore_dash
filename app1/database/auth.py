# C:\Aquacore_Dash\app1\database\auth.py
import sqlite3
from database.db import DB_PATH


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
        conn.execute("""
            INSERT INTO usuarios (username, password, nombre, rol)
            VALUES ('admin', 'admin123', 'Administrador', 'admin')
        """)
    conn.commit()
    conn.close()


def validar_login(username: str, password: str):
    if not username or not password:
        return None
    conn = get_connection()
    cur = conn.execute("""
        SELECT id, username, nombre, rol
        FROM   usuarios
        WHERE  username = ?
          AND  password = ?
          AND  activo   = 1
    """, (username.strip(), password))
    row = cur.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def cambiar_password(username: str, password_actual: str, password_nueva: str):
    if not validar_login(username, password_actual):
        return False, "Contraseña actual incorrecta"
    if len(password_nueva) < 4:
        return False, "La contraseña debe tener al menos 4 caracteres"
    conn = get_connection()
    conn.execute("UPDATE usuarios SET password=? WHERE username=?",
                 (password_nueva, username))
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
                 (username.strip(), password, nombre.strip(), rol))
    conn.commit()
    conn.close()


def actualizar_usuario(id_usr: int, nombre: str, password: str, rol: str, activo: int):
    conn = get_connection()
    if password:
        conn.execute("UPDATE usuarios SET nombre=?, password=?, rol=?, activo=? WHERE id=?",
                     (nombre, password, rol, activo, id_usr))
    else:
        conn.execute("UPDATE usuarios SET nombre=?, rol=?, activo=? WHERE id=?",
                     (nombre, rol, activo, id_usr))
    conn.commit()
    conn.close()