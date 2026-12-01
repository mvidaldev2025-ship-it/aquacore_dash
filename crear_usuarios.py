"""Crear o cambiar la contraseña de un usuario de AquaCore (de forma interactiva).

No escribir usuarios ni contraseñas en este archivo: el repo es público.
Se guardan cifradas (hash) en la base.

Uso en el servidor:
    docker exec -it aquacore_dash python crear_usuarios.py
Uso en local (desde la carpeta del repo):
    .venv/Scripts/python crear_usuarios.py
"""
import os
import sys
from getpass import getpass

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAIZ, "app1"))

from database.auth import (init_usuarios, crear_usuario, get_connection,  # noqa: E402
                           _hash)

ROLES = ("admin", "operador")


def pedir(texto, obligatorio=True):
    while True:
        valor = input(texto).strip()
        if valor or not obligatorio:
            return valor
        print("  Este dato es obligatorio.")


def pedir_password():
    while True:
        p1 = getpass("Contraseña (no se muestra): ")
        if len(p1) < 8:
            print("  Mínimo 8 caracteres.")
            continue
        if p1 != getpass("Repetir contraseña: "):
            print("  No coinciden, intente de nuevo.")
            continue
        return p1


def main():
    init_usuarios()
    username = pedir("Usuario: ")

    conn = get_connection()
    existe = conn.execute("SELECT id FROM usuarios WHERE username=?", (username,)).fetchone()
    conn.close()

    if existe:
        print(f"El usuario '{username}' ya existe. Se cambiará su contraseña.")
        password = pedir_password()
        conn = get_connection()
        conn.execute("UPDATE usuarios SET password=? WHERE id=?", (_hash(password), existe["id"]))
        conn.commit()
        conn.close()
        print("Contraseña actualizada.")
        return

    nombre = pedir("Nombre completo: ")
    rol = ""
    while rol not in ROLES:
        rol = pedir(f"Rol {ROLES}: ").lower()
    password = pedir_password()
    crear_usuario(username, password, nombre, rol)
    print(f"Usuario '{username}' creado con rol '{rol}'.")


if __name__ == "__main__":
    main()
