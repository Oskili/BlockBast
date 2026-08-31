import os
import sys
import json
import threading
import subprocess
import urllib.request
import webbrowser
from src.config import GAME_VERSION, GITHUB_REPO


class AutoUpdater:
    def __init__(self, repo=GITHUB_REPO, current_version=GAME_VERSION):
        # Normalize repo to "owner/repo" format even if full URL is passed
        clean_repo = repo
        if "github.com/" in clean_repo:
            clean_repo = clean_repo.split("github.com/")[-1]
        if clean_repo.endswith(".git"):
            clean_repo = clean_repo[:-4]
        self.repo = clean_repo.strip("/")
        self.current_version = current_version
        self.latest_version = None
        self.download_url = None
        self.release_page_url = None
        self.update_available = False
        self.is_checking = False
        self.is_downloading = False
        self.download_progress = 0.0  # 0.0 to 1.0
        self.status_message = ""

    def check_async(self, on_finish=None):
        """Checks for updates in a background thread to prevent UI freezing."""
        if self.is_checking:
            return
        self.is_checking = True

        def _worker():
            try:
                url = f"https://api.github.com/repos/{self.repo}/releases/latest"
                req = urllib.request.Request(
                    url,
                    headers={"User-Agent": "BlockBlast-Updater", "Accept": "application/vnd.github.v3+json"}
                )
                with urllib.request.urlopen(req, timeout=3.5) as resp:
                    if resp.status == 200:
                        data = json.loads(resp.read().decode("utf-8"))
                        tag = data.get("tag_name", "").lstrip("v").strip()
                        self.release_page_url = data.get("html_url", f"https://github.com/{self.repo}/releases")

                        if tag and self._is_newer(tag, self.current_version):
                            self.latest_version = tag
                            self.update_available = True
                            self.status_message = f"¡Nueva versión v{tag} disponible!"

                            # Look for .exe or .zip in release assets
                            assets = data.get("assets", [])
                            for asset in assets:
                                name = asset.get("name", "").lower()
                                if name.endswith(".exe") or name.endswith(".zip"):
                                    self.download_url = asset.get("browser_download_url")
                                    break
                            if not self.download_url and assets:
                                self.download_url = assets[0].get("browser_download_url")
            except Exception:
                # Offline, rate limited, or private repo -> ignore gracefully
                pass
            finally:
                self.is_checking = False
                if on_finish:
                    on_finish(self.update_available, self.latest_version)

        t = threading.Thread(target=_worker, daemon=True)
        t.start()

    def start_download_and_install(self, on_complete=None):
        """Downloads the new release and replaces the executable."""
        if self.is_downloading:
            return
        if not self.download_url:
            if self.release_page_url:
                webbrowser.open(self.release_page_url)
            return

        self.is_downloading = True
        self.status_message = "Descargando actualización..."

        def _download_worker():
            try:
                is_frozen = getattr(sys, 'frozen', False)
                exe_path = sys.executable if is_frozen else None

                # Game root directory (independent of working directory)
                game_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")) if not is_frozen else os.path.dirname(exe_path)
                target_filename = "BlockBlast_update.exe" if (is_frozen and self.download_url.endswith(".exe")) else "BlockBlast_update.zip"
                target_path = os.path.join(game_dir, target_filename)

                # Stream download with progress tracking
                req = urllib.request.Request(self.download_url, headers={"User-Agent": "BlockBlast-Updater"})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    total_size = int(resp.headers.get("content-length", 0))
                    downloaded = 0
                    chunk_size = 64 * 1024
                    with open(target_path, "wb") as f:
                        while True:
                            chunk = resp.read(chunk_size)
                            if not chunk:
                                break
                            f.write(chunk)
                            downloaded += len(chunk)
                            if total_size > 0:
                                self.download_progress = min(1.0, downloaded / total_size)

                self.download_progress = 1.0
                self.status_message = "Instalando y reiniciando..."

                if is_frozen and target_filename.endswith(".exe"):
                    current_pid = os.getpid()
                    cmd = (
                        f'Start-Sleep -Milliseconds 600; '
                        f'Wait-Process -Id {current_pid} -Timeout 5 -ErrorAction SilentlyContinue; '
                        f'Move-Item -Force "{target_path}" "{exe_path}"; '
                        f'Start-Process "{exe_path}"'
                    )
                    subprocess.Popen(["powershell", "-WindowStyle", "Hidden", "-Command", cmd], shell=False)
                    if on_complete:
                        on_complete()
                    sys.exit(0)
                else:
                    # Portable / Zip mode: safe in-place upgrade with user data preservation & complete cleanup
                    temp_dir = os.path.join(game_dir, "_update_temp")
                    main_py_path = os.path.join(game_dir, "main.py")
                    bat_path = os.path.join(game_dir, "Jugar.bat")
                    current_pid = os.getpid()

                    ps_commands = [
                        "$ErrorActionPreference = 'SilentlyContinue'",
                        f"Wait-Process -Id {current_pid} -Timeout 6 -ErrorAction SilentlyContinue",
                        "Start-Sleep -Seconds 1",
                        f"if (Test-Path '{game_dir}\\data.json') {{ Copy-Item -Path '{game_dir}\\data.json' -Destination '{game_dir}\\data_save.tmp' -Force }}",
                        f"if (Test-Path '{temp_dir}') {{ Remove-Item -Path '{temp_dir}' -Recurse -Force }}",
                        f"Expand-Archive -Path '{target_path}' -DestinationPath '{temp_dir}' -Force",
                        f"$src = if (Test-Path '{temp_dir}\\BlockBlast_Portable') {{ '{temp_dir}\\BlockBlast_Portable' }} else {{ '{temp_dir}' }}",
                        f"if (Test-Path \"$src\\src\") {{ Copy-Item -Path \"$src\\src\" -Destination '{game_dir}' -Recurse -Force }}",
                        f"Get-ChildItem -Path $src -File | ForEach-Object {{ if ($_.Name -ne 'data.json' -and $_.Name -ne 'data.json.bak') {{ Copy-Item -Path $_.FullName -Destination '{game_dir}' -Force }} }}",
                        f"if (Test-Path \"$src\\runtime\") {{ Copy-Item -Path \"$src\\runtime\\*\" -Destination '{game_dir}\\runtime' -Recurse -Force -ErrorAction SilentlyContinue }}",
                        f"if (Test-Path '{game_dir}\\data_save.tmp') {{ Move-Item -Path '{game_dir}\\data_save.tmp' -Destination '{game_dir}\\data.json' -Force }}",
                        f"if (Test-Path '{temp_dir}') {{ Remove-Item -Path '{temp_dir}' -Recurse -Force }}",
                        f"if (Test-Path '{target_path}') {{ Remove-Item -Path '{target_path}' -Force }}",
                        f"Get-ChildItem -Path '{game_dir}\\src' -Filter '__pycache__' -Recurse -Directory | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue",
                        f"if (Test-Path '{bat_path}') {{ Start-Process -FilePath '{bat_path}' -WorkingDirectory '{game_dir}' }} else {{ Start-Process -FilePath '{sys.executable}' -ArgumentList '{main_py_path}' -WorkingDirectory '{game_dir}' }}"
                    ]
                    cmd = "; ".join(ps_commands)
                    subprocess.Popen(["powershell", "-WindowStyle", "Hidden", "-Command", cmd], shell=False)
                    if on_complete:
                        on_complete()
                    sys.exit(0)
            except Exception as e:
                self.status_message = f"Error al actualizar: {str(e)[:30]}"
                self.is_downloading = False
            finally:
                self.is_downloading = False

        t = threading.Thread(target=_download_worker, daemon=True)
        t.start()

    def _is_newer(self, remote_ver, local_ver):
        try:
            r_parts = [int(p) for p in remote_ver.split(".") if p.isdigit()]
            l_parts = [int(p) for p in local_ver.split(".") if p.isdigit()]
            return r_parts > l_parts
        except Exception:
            return remote_ver != local_ver
