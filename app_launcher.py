"""Process manager for launching and managing real Streamlit, Gradio, and React UIs."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import httpx

BASE_DIR = Path(__file__).resolve().parent
GRADIO_BOOT = BASE_DIR / "gradio_boot.py"
APP_LOG_DIR = BASE_DIR / "data" / "app_logs"
MAX_RUNNING_APPS = max(1, int(os.getenv("MAX_RUNNING_APPS", "2")))


def detect_real_ui(project_id: str, folder: Path) -> dict[str, Any] | None:
    """Return real UI metadata (kind and entry path) for a project folder."""
    pid = project_id.lower()

    if pid == "competition":
        dist_dir = folder / "frontend" / "dist"
        if (dist_dir / "index.html").is_file():
            return {"kind": "react", "entry": str(dist_dir)}

    if pid == "challange":
        st_app = folder / "frontend" / "streamlit_app.py"
        if st_app.is_file():
            return {"kind": "streamlit", "entry": str(st_app), "backend": str(folder / "Backend" / "main.py")}

    if pid == "student-queries":
        gradio_app = folder / "QnA Academic Chatbot" / "app.py"
        if gradio_app.is_file():
            return {"kind": "gradio", "entry": str(gradio_app)}

    app_py = folder / "app.py"
    if app_py.is_file():
        head = app_py.read_text(encoding="utf-8", errors="ignore")[:3000]
        if "import streamlit" in head or "from streamlit" in head:
            return {"kind": "streamlit", "entry": str(app_py)}
        if "import gradio" in head or "from gradio" in head:
            return {"kind": "gradio", "entry": str(app_py)}

    return None


def _find_free_port(start: int = 8601) -> int:
    for port in range(start, start + 100):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError("No free internal port available.")


def _port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", port)) == 0


class AppProcessManager:
    """Manages on-demand Streamlit/Gradio subprocesses behind FastAPI reverse proxy."""

    def __init__(self) -> None:
        self.running: dict[str, dict[str, Any]] = {}
        self.helper_procs: list[subprocess.Popen[Any]] = []

    def _evict_oldest_if_needed(self, keep_id: str) -> None:
        alive = [pid for pid, info in self.running.items() if pid != keep_id and info["proc"].poll() is None]
        while len(alive) >= MAX_RUNNING_APPS:
            oldest_id = min(alive, key=lambda pid: self.running[pid]["started_at"])
            self.stop_app(oldest_id)
            alive.remove(oldest_id)

    def _ensure_challange_backend(self, backend_main: Path) -> None:
        if _port_open(8000) or not backend_main.is_file():
            return
        proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"],
            cwd=str(backend_main.parent),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.helper_procs.append(proc)

    def start_app(self, project: dict[str, Any]) -> dict[str, Any]:
        project_id = project["id"]
        ui_info = project.get("real_ui")
        if not ui_info:
            raise ValueError(f"Project '{project['name']}' has no interactive UI entrypoint.")

        kind = ui_info["kind"]
        if kind == "react":
            return {"project_id": project_id, "kind": "react", "url": f"/apps/{project_id}/", "status": "ready"}

        existing = self.running.get(project_id)
        if existing and existing["proc"].poll() is None:
            return {
                "project_id": project_id,
                "kind": existing["kind"],
                "port": existing["port"],
                "url": f"/apps/{project_id}/",
                "status": "running",
            }

        self._evict_oldest_if_needed(project_id)

        if project_id == "challange" and ui_info.get("backend"):
            self._ensure_challange_backend(Path(ui_info["backend"]))

        entry = Path(ui_info["entry"])
        port = _find_free_port(8601)
        root_path = f"/apps/{project_id}"
        env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

        if kind == "streamlit":
            cmd = [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                str(entry),
                "--server.port",
                str(port),
                "--server.address",
                "127.0.0.1",
                "--server.baseUrlPath",
                root_path,
                "--server.headless",
                "true",
                "--server.enableCORS",
                "false",
                "--server.enableXsrfProtection",
                "false",
                "--browser.gatherUsageStats",
                "false",
            ]
            probe_url = f"http://127.0.0.1:{port}{root_path}/"
        elif kind == "gradio":
            cmd = [sys.executable, str(GRADIO_BOOT), str(entry), str(port), root_path]
            probe_url = f"http://127.0.0.1:{port}/"
        else:
            raise ValueError(f"Unsupported UI kind: {kind}")

        APP_LOG_DIR.mkdir(parents=True, exist_ok=True)
        log_path = APP_LOG_DIR / f"{project_id}.log"
        log_file = open(log_path, "w", encoding="utf-8", errors="replace")

        proc = subprocess.Popen(
            cmd,
            cwd=str(entry.parent),
            env=env,
            stdout=log_file,
            stderr=subprocess.STDOUT,
        )

        deadline = time.time() + 45.0
        ready = False
        with httpx.Client(timeout=2.0) as client:
            while time.time() < deadline:
                if proc.poll() is not None:
                    log_file.flush()
                    err_tail = log_path.read_text(encoding="utf-8", errors="replace")[-800:]
                    log_file.close()
                    raise RuntimeError(f"{kind.title()} app exited early: {err_tail}")
                try:
                    r = client.get(probe_url)
                    if r.status_code < 500:
                        ready = True
                        break
                except Exception:
                    pass
                time.sleep(0.5)

        if not ready:
            proc.terminate()
            log_file.close()
            raise TimeoutError(f"Timed out waiting for {project['name']} ({kind}) to start.")

        self.running[project_id] = {
            "proc": proc,
            "port": port,
            "kind": kind,
            "root_path": root_path,
            "log_file": log_file,
            "started_at": time.time(),
        }
        return {
            "project_id": project_id,
            "kind": kind,
            "port": port,
            "url": f"{root_path}/",
            "status": "running",
        }

    def get_running_info(self, project_id: str) -> dict[str, Any] | None:
        info = self.running.get(project_id)
        if info and info["proc"].poll() is None:
            return info
        return None

    def stop_app(self, project_id: str) -> bool:
        info = self.running.pop(project_id, None)
        if not info:
            return False
        proc = info["proc"]
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
        log_file = info.get("log_file")
        if log_file and not log_file.closed:
            log_file.close()
        return True

    def stop_all(self) -> None:
        for pid in list(self.running.keys()):
            self.stop_app(pid)
        for proc in self.helper_procs:
            if proc.poll() is None:
                proc.terminate()
        self.helper_procs.clear()
