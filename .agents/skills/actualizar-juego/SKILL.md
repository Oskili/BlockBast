---
name: actualizar-juego
description: Automatiza la creación y publicación de una nueva versión del juego BlockBlast en GitHub Releases, empaquetando la versión portable con auto-actualización para todos los jugadores. Usar cuando el usuario pida actualizar el juego, publicar una versión, hacer release o subir una update.
---

# Skill: Actualizar y Publicar Juego (BlockBlast)

Esta skill permite compilar, versionar y publicar automáticamente una nueva actualización de **BlockBlast** para que todos los jugadores conectados reciban la notificación de actualización dentro del juego y se actualicen con un clic.

## Cuándo usar esta Skill

Úsala cuando el usuario mencione:
- "Actualiza el juego"
- "Publica una nueva versión"
- "Saca una release / update"
- "Sube la versión X.X.X"
- "Genera el parche para mis amigos"

---

## Flujo Automatizado de Ejecución

Para realizar la actualización completa de forma automática:

### 1. Determinar la nueva versión
Revisa la versión actual en `src/config.py` (`GAME_VERSION`).
Pregunta o deduce si se trata de un incremento:
- **Patch (por defecto):** correcciones o mejoras menores (ej. `1.0.0` -> `1.0.1`).
- **Minor:** nuevas piezas, modos o funciones (ej. `1.0.0` -> `1.1.0`).
- **Major:** cambios radicales en el juego (ej. `1.0.0` -> `2.0.0`).

### 2. Ejecutar el script automatizado
Ejecuta el script de publicación pasando la versión deseada:

```powershell
python scripts/publish_release.py <version_o_tipo> "[Notas de la versión]"
```

*Ejemplos:*
- `python scripts/publish_release.py 1.0.1 "Mejoras de rendimiento y nuevos temas"`
- `python scripts/publish_release.py patch`

### 3. Qué hace el script automáticamente:
1. **Actualiza `src/config.py`** con el nuevo valor de `GAME_VERSION`.
2. **Construye el paquete portable** (`dist/BlockBlast_v<version>_Portable.zip`) usando `build_portable.py`.
3. **Crea el commit y el tag de Git** (`git tag v<version>`) y hace `git push --tags`.
4. **Publica la Release en GitHub**:
   - Si `gh` (GitHub CLI) está autenticado, crea el release y adjunta el `.zip` automáticamente.
   - Si no está autenticado, abre la página de creación de Releases en GitHub (`https://github.com/Oskili/BlockBast/releases/new`) y señala la ruta del archivo `.zip` generado para arrastrarlo y publicarlo.

---

## Autenticación única de GitHub CLI (Opcional para 100% automatización sin navegador)

Para que el script pueda subir el `.zip` a GitHub directamente desde la terminal sin abrir el navegador:
```powershell
gh auth login
```
*(Seleccionar GitHub.com -> HTTPS -> Yes -> Login with a web browser)*.
Una vez hecho, cada llamada a esta skill publicará la release inmediatamente.
