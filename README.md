# AquaCore Dash — Demo

App Dash para la gestión de camaroneras: corridas, control de costos, proyecciones y gestión de datos.

- Demo: https://demo.aquacoredemo.gentechsoft.com
- Despliegue: Docker (`docker-compose up -d`, puerto 8051)

---

## Usuarios y contraseñas

> **Nunca escribir usuarios ni contraseñas en el código ni en este README: el repo es público.**

- Las contraseñas se guardan **cifradas** (hash `scrypt`) en la tabla `usuarios`.
- El **admin inicial** se crea al arrancar solo si no hay usuarios, con la clave de la variable `AQUACORE_ADMIN_PASSWORD`.
  En el servidor va en `/var/www/aquacore_dash/.env`, que **no se sube a git**:
  ```bash
  echo 'AQUACORE_ADMIN_PASSWORD=<clave-nueva-larga>' > /var/www/aquacore_dash/.env
  chmod 600 /var/www/aquacore_dash/.env
  ```
  Si no existe, se genera una clave al azar y se muestra **una sola vez** en `docker logs aquacore_dash`.
- **Crear un usuario o cambiar su contraseña** (el script pregunta los datos; no se escriben en ningún archivo):
  ```bash
  docker exec -it aquacore_dash python crear_usuarios.py
  ```
- ⚠️ Como la base va dentro de la imagen Docker, **después de cada deploy hay que volver a crear los usuarios** (salvo el admin inicial), hasta que la base se guarde en un volumen.

---

## Historial de cambios

### 2026-12-01: Usuarios y contraseñas fuera del código

| Antes | Ahora | Archivos |
|---|---|---|
| Las contraseñas se guardaban tal cual en la base | Se guardan cifradas (hash). Las que ya existen se cifran solas al arrancar | `app1/database/auth.py` |
| El admin inicial tenía una clave fija escrita en el código | La clave viene de `AQUACORE_ADMIN_PASSWORD` (`.env` en el servidor) o se genera al azar | `app1/database/auth.py`, `docker-compose.yml` |
| `crear_usuarios.py` tenía usuarios y claves escritos | Pregunta usuario, rol y contraseña al ejecutarlo | `crear_usuarios.py` |
| La copia de código tenía la clave fija | Borrada | `todo_mi_aquacore_dash.txt` |

**Al desplegar:** usar **contraseñas nuevas**. Las anteriores siguen en el historial público de git y ya no son seguras.

### 2026-12-01: Correcciones para presentar el demo (MVP)

Errores encontrados probando el demo en vivo y corregidos en un solo commit sobre `main` (después de `c632f45`).

| # | Error | Corrección | Archivos |
|---|-------|------------|----------|
| 1 | La barra roja "Versión Demo" tapaba el navbar: no se podía pulsar el menú ☰, el logo ni "Cerrar sesión". | La barra tiene ahora una altura fija (variable CSS `--demo-banner-h: 36px`) y el navbar, el sidebar y el contenido bajan esa altura. En la versión final sin barra se pone `0px`. | `app1/assets/aquacore.css`, `app1/app.py`, `app1/components/sidebar.py` |
| 2 | Error 500 en Proyecciones: la "Consola de parámetros" salía vacía. | El bloque CAP solo se ejecuta si hay estadísticos, `modelo`/`sensi` empiezan vacíos y los valores `None` ya no rompen el formato de los números. | `app1/components/proyecciones/panel_consola_proy.py` |
| 3 | Los sub-menús del sidebar (Análisis, Seguimiento, Llenado de plantilla, Costos AP…) abrían siempre la primera pestaña. | Cada item enlaza a su pestaña con `?tab=...` y las páginas leen ese parámetro (si la pestaña no es válida, abre la de siempre). | `app1/components/sidebar.py`, `app1/pages/page_control_costos.py`, `app1/pages/page_corridas.py`, `app1/pages/page_gestion_datos.py` |
| 4 | Proyección Múltiple estaba abierta pero no está terminada (sus números no cuadraban con Proyecciones). | Bloqueada: gris con 🔒 en el sidebar y pestaña deshabilitada. | `app1/components/sidebar.py`, `app1/pages/page_control_costos.py` |
| 5 | Lotes Liquidados tenía candado en el sidebar, pero en las pestañas se veía normal. | La pestaña muestra 🔒. | `app1/pages/page_control_costos.py` |
| 6 | Empresas Bot estaba abierta para cualquier usuario. | Bloqueada por defecto con 🔒. Solo se desbloquea para usuarios con rol `admin`. | `app1/pages/page_gestion_datos.py` |

Todo se probó en local con Chrome: navbar, ☰, sub-menús, consola de Proyecciones sin errores, candados, y Empresas Bot como admin y como operador.

#### Cómo desplegar (servidor, por PuTTY)

1. **Verificar el servidor:**
   ```bash
   cd /var/www/aquacore_dash
   git status                            # debe estar limpio; si hay cambios, PARAR
   git log -1 --oneline                  # ANOTAR este hash (para volver atrás)
   git fetch origin
   git log --oneline HEAD..origin/main   # solo debe salir el commit "fix: correcciones demo MVP (2026-12-01)"
   docker ps --filter name=aquacore_dash # el contenedor debe estar "Up"
   ```
2. **Respaldar la base del contenedor** (el `build` la reemplaza por la de git):
   ```bash
   mkdir -p ~/backups
   docker cp aquacore_dash:/app/Base_de_Datos/Aquacore_Mig.db ~/backups/Aquacore_Mig_$(date +%F_%H%M).db
   ```
3. **Desplegar:**
   ```bash
   git pull --ff-only && docker-compose build && docker-compose up -d
   docker logs --tail 50 aquacore_dash   # no debe haber Traceback
   ```
4. **Si algo sale mal, volver atrás:**
   ```bash
   git reset --hard <HASH_ANOTADO> && docker-compose build && docker-compose up -d
   ```

#### Comprobar después del deploy (en el navegador)

- [ ] La barra roja se ve y **debajo** está el navbar completo: ☰, logo AquaCore, usuario y botón de apagar.
- [ ] ☰ esconde y muestra el sidebar.
- [ ] "Cerrar sesión" pide confirmación y cierra la sesión.
- [ ] Proyecciones → GOLDCAMARON / BALOSA / 001 L04 / P11 → Consultar: la **Consola de parámetros** muestra texto. En la consola del navegador (F12) no aparece ningún error 500.
- [ ] Cada sub-menú del sidebar (Análisis, Seguimiento, Llenado de plantilla, Costos AP…) abre **su** pestaña.
- [ ] Proy. múltiple y Lotes liquidados: grises con 🔒 en el sidebar; sus pestañas tienen 🔒 y no se abren.
- [ ] Empresas Bot: con un usuario **admin** se abre sin candado; con un usuario **operador** (p. ej. el de demo) sale con 🔒 y no se abre.
- [ ] Vista Tabular, Vista por Reporte y Seguimiento consultan y muestran datos.

#### Pendiente (no incluido en estas correcciones)

- **Seguridad:** el repo es público y las contraseñas viejas siguen en el historial de git. Cambiarlas todas al desplegar y valorar pasar el repo a privado.
- **Seguridad:** el rol se guarda en la sesión del navegador. Para la versión final hay que validarlo en el servidor.
- **Datos:** sobrevivencia de más del 100% y el día 11 duplicado en la tabla de Proyecciones (corrida 001 L04, P11).
- **Visual:** tablas AG Grid con fondo blanco y "No Rows To Show" en inglés, textos "en construcción" poco legibles, "Params. Proyección" sin cabecera.
- **Infraestructura:** la base `.db` está en git y dentro de la imagen Docker, así que cada deploy reemplaza la base del demo. (El `.gitignore` ya lo arregló Marcos en `c632f45`.)
