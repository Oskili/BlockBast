import os
import sys
import re
import subprocess
import webbrowser

CONFIG_PATH = os.path.join("src", "config.py")
BUILD_SCRIPT = "build_portable.py"


def log(msg):
    print(f"[*] {msg}")


def get_current_version():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    match = re.search(r'GAME_VERSION\s*=\s*["\']([^"\']+)["\']', content)
    if match:
        return match.group(1)
    return "1.0.0"


def bump_version_string(ver, part="patch"):
    parts = ver.split(".")
    while len(parts) < 3:
        parts.append("0")
    major, minor, patch = int(parts[0]), int(parts[1]), int(parts[2])
    if part == "major":
        major += 1
        minor = 0
        patch = 0
    elif part == "minor":
        minor += 1
        patch = 0
    else:
        patch += 1
    return f"{major}.{minor}.{patch}"


def update_config_version(new_version):
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    new_content = re.sub(
        r'GAME_VERSION\s*=\s*["\'][^"\']+["\']',
        f'GAME_VERSION = "{new_version}"',
        content
    )
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        f.write(new_content)
    log(f"src/config.py actualizado a versión: v{new_version}")


def run_cmd(cmd, check=True):
    log(f"Ejecutando: {cmd}")
    return subprocess.run(cmd, shell=True, check=check)


def publish(new_version=None, release_notes=None):
    current = get_current_version()
    if not new_version:
        new_version = bump_version_string(current, "patch")
    elif new_version in ("patch", "minor", "major"):
        new_version = bump_version_string(current, new_version)

    tag = f"v{new_version}" if not new_version.startswith("v") else new_version
    clean_ver = tag.lstrip("v")
    notes = release_notes or f"Lanzamiento de BlockBlast {tag}"

    log(f"--- Publicando actualización {tag} (Versión anterior: v{current}) ---")

    # 1. Actualizar config.py
    update_config_version(clean_ver)

    # 2. Compilar paquete portable
    log("Generando paquete portable...")
    run_cmd(f"{sys.executable} {BUILD_SCRIPT}")

    zip_file = os.path.join("dist", f"BlockBlast_v{clean_ver}_Portable.zip")
    if not os.path.exists(zip_file):
        log(f"ERROR: No se encontró el archivo esperado: {zip_file}")
        return

    # 3. Git commit & tag
    try:
        run_cmd("git add .")
        run_cmd(f'git commit -m "Release {tag}"', check=False)
        run_cmd(f"git tag -a {tag} -m \"{notes}\"", check=False)
        run_cmd("git push", check=False)
        run_cmd("git push --tags", check=False)
    except Exception as e:
        log(f"Nota en Git: {e}")

    # 4. Publicar en GitHub Release con GitHub CLI si está disponible
    gh_success = False
    try:
        auth_check = subprocess.run("gh auth status", shell=True, capture_output=True, text=True)
        if auth_check.returncode == 0:
            log("GitHub CLI autenticado. Creando Release en GitHub...")
            cmd = f'gh release create {tag} "{zip_file}" --title "{tag}" --notes "{notes}"'
            res = subprocess.run(cmd, shell=True)
            if res.returncode == 0:
                gh_success = True
                log(f"¡Release {tag} creada exitosamente en GitHub!")
    except Exception:
        pass

    if not gh_success:
        log("No se pudo usar GitHub CLI para la subida directa.")
        log(f"El archivo ZIP listo para subir está en: {os.path.abspath(zip_file)}")
        url = f"https://github.com/Oskili/BlockBast/releases/new?tag={tag}&title={tag}"
        log(f"Abriendo página de GitHub Releases para adjuntar el archivo...")
        webbrowser.open(url)


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else None
    notes = sys.argv[2] if len(sys.argv) > 2 else None
    publish(target, notes)
