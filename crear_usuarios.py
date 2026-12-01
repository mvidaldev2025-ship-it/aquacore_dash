import sys
sys.path.insert(0, '/app')
from app1.database.auth import crear_usuario, init_usuarios

init_usuarios()
crear_usuario("demo1", "UsuarioDemo1", "Usuario Demo", "operador")
crear_usuario("admin", "Admin1234", "Administrador", "admin")
crear_usuario("gmolina", "German2026", "Germán Molina", "admin")
print("Usuarios creados OK")
