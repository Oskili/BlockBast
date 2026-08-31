import os
import sys
import shutil
import zipfile
import urllib.request
import subprocess

from src.config import GAME_VERSION

PYTHON_EMBED_URL = "https://www.python.org/ftp/python/3.12.8/python-3.12.8-embed-amd64.zip"
GET_PIP_URL = "https://bootstrap.pypa.io/get-pip.py"
DIST_DIR = os.path.join(os.getcwd(), "dist")
PORTABLE_DIR = os.path.join(DIST_DIR, "BlockBlast_Portable")
ZIP_OUTPUT = os.path.join(DIST_DIR, f"BlockBlast_v{GAME_VERSION}_Portable.zip")


def log(msg):
    print(f"[*] {msg}")


def build():
    log("Iniciando creacion del paquete portable...")
    os.makedirs(DIST_DIR, exist_ok=True)

    # 1. Clean previous build
    if os.path.exists(PORTABLE_DIR):
        shutil.rmtree(PORTABLE_DIR)
    os.makedirs(PORTABLE_DIR, exist_ok=True)
    runtime_dir = os.path.join(PORTABLE_DIR, "runtime")
    os.makedirs(runtime_dir, exist_ok=True)

    # 2. Download Python Embeddable
    embed_zip = os.path.join(DIST_DIR, "python_embed.zip")
    if not os.path.exists(embed_zip):
        log("Descargando Python oficial portable firmado desde python.org...")
        urllib.request.urlretrieve(PYTHON_EMBED_URL, embed_zip)
    else:
        log("Usando archivo cacheado de Python portable...")

    # 3. Extract Python Embeddable
    log("Extrayendo entorno de Python...")
    with zipfile.ZipFile(embed_zip, 'r') as zip_ref:
        zip_ref.extractall(runtime_dir)

    # 4. Configure ._pth file to allow site-packages & current directory
    for fname in os.listdir(runtime_dir):
        if fname.endswith("._pth"):
            pth_file = os.path.join(runtime_dir, fname)
            with open(pth_file, "r") as f:
                content = f.read()
            new_content = content.replace("#import site", "import site")
            if "import site" not in new_content:
                new_content += "\nimport site\n"
            new_content += "\n..\nLib/site-packages\n"
            with open(pth_file, "w") as f:
                f.write(new_content)
            break

    # 5. Install pip and dependencies inside the portable runtime
    python_exe = os.path.join(runtime_dir, "python.exe")
    get_pip_file = os.path.join(DIST_DIR, "get-pip.py")
    if not os.path.exists(get_pip_file):
        log("Descargando get-pip.py...")
        urllib.request.urlretrieve(GET_PIP_URL, get_pip_file)

    log("Instalando pip en el entorno portable...")
    subprocess.run([python_exe, get_pip_file, "--no-warn-script-location"], check=True)

    log("Instalando Pygame en el paquete...")
    subprocess.run([python_exe, "-m", "pip", "install", "pygame-ce", "--no-warn-script-location", "--no-cache-dir"], check=True)

    # Clean pip and temporary cache from runtime to minimize zip size
    pip_dir = os.path.join(runtime_dir, "Lib", "site-packages", "pip")
    if os.path.exists(pip_dir):
        shutil.rmtree(pip_dir, ignore_errors=True)
    scripts_dir = os.path.join(runtime_dir, "Scripts")
    if os.path.exists(scripts_dir):
        shutil.rmtree(scripts_dir, ignore_errors=True)

    # 6. Copy Game Code
    log("Copiando codigo del juego...")
    shutil.copytree("src", os.path.join(PORTABLE_DIR, "src"))
    shutil.copy("main.py", os.path.join(PORTABLE_DIR, "main.py"))
    if os.path.exists("data.json"):
        shutil.copy("data.json", os.path.join(PORTABLE_DIR, "data.json"))
    if os.path.exists("README.md"):
        shutil.copy("README.md", os.path.join(PORTABLE_DIR, "README.md"))

    # 7. Create Jugar.bat launcher
    log("Creando lanzadores directos...")
    bat_content = (
        "@echo off\r\n"
        "title BlockBlast\r\n"
        "cd /d \"%~dp0\"\r\n"
        "start \"\" \"%~dp0runtime\\pythonw.exe\" \"%~dp0main.py\"\r\n"
    )
    with open(os.path.join(PORTABLE_DIR, "Jugar.bat"), "w", encoding="utf-8") as f:
        f.write(bat_content)

    # 8. Create ZIP archive with maximum compression
    log("Comprimiendo en archivo ZIP final para compartir...")
    if os.path.exists(ZIP_OUTPUT):
        os.remove(ZIP_OUTPUT)

    with zipfile.ZipFile(ZIP_OUTPUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zipf:
        for root, dirs, files in os.walk(PORTABLE_DIR):
            for file in files:
                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, os.path.dirname(PORTABLE_DIR))
                zipf.write(abs_path, rel_path)

    log(f"¡Exito! Paquete creado en:\n{ZIP_OUTPUT}")


if __name__ == "__main__":
    build()
