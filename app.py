"""FastAPI backend for Shahzaib Arain's AI & Data Science Portfolio.

Connects to haa924/shahzaib-portfolio on GitHub, selectively syncs project code
and models (skipping heavy installers/virtualenvs/raw datasets), discovers projects,
runs live Python inference, and serves the portfolio frontend for local or
Hugging Face Spaces deployment.
"""

from __future__ import annotations

import asyncio
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import zipfile
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
import joblib
import numpy as np
import websockets
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel, Field

from app_launcher import AppProcessManager, detect_real_ui
from project_runners import describe_known_project, execute_known_runner

try:
    import onnxruntime as ort
except ImportError:  # pragma: no cover
    ort = None

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
REPO_CACHE_DIR = BASE_DIR / "repo_cache"
LOCAL_PROJECTS_DIR = BASE_DIR / "projects"
DATA_DIR = BASE_DIR / "data"

GITHUB_REPO = os.getenv("GITHUB_REPO", "haa924/shahzaib-portfolio").strip()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
GITHUB_BRANCH = os.getenv("GITHUB_BRANCH", "").strip()

IGNORE_DIRS = {
    ".git",
    ".github",
    "__pycache__",
    ".ipynb_checkpoints",
    ".gradio",
    "node_modules",
    "venv",
    ".venv",
    "assets",
    "static",
    "repo_cache",
    "data",
    "projects",
    "PlantVillageData",
    "files",
}

SKIP_DOWNLOAD_EXTS = {".msi", ".exe", ".zip", ".tar", ".gz", ".rar", ".7z", ".mp4", ".avi", ".mov"}
MAX_SYNC_FILE_BYTES = 20 * 1024 * 1024  # 20 MB per file

STATE: dict[str, Any] = {
    "github_status": {
        "repo": GITHUB_REPO,
        "repo_url": f"https://github.com/{GITHUB_REPO}",
        "connected": False,
        "http_status": None,
        "branch": GITHUB_BRANCH or None,
        "commit_sha": None,
        "last_synced": None,
        "project_count": 0,
        "error": None,
    },
    "projects": [],
    "onnx_sessions": {},
    "sklearn_models": {},
}


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    email: str = Field(..., pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    message: str = Field(..., min_length=1, max_length=5000)


def _github_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "shahzaib-portfolio-backend",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return headers


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-").lower()
    return slug or "project"


def _prettify_name(value: str) -> str:
    cleaned = re.sub(r"[-_]+", " ", value).strip()
    return cleaned.title() if cleaned else "Untitled Project"


def _read_readme_summary(folder: Path) -> tuple[str | None, str | None, str]:
    for name in ("README.md", "readme.md", "Readme.md"):
        readme_path = folder / name
        if readme_path.is_file():
            text = readme_path.read_text(encoding="utf-8", errors="replace")
            title = None
            paragraphs: list[str] = []
            for line in text.splitlines():
                stripped = line.strip()
                if not stripped:
                    continue
                if stripped.startswith("#") and title is None:
                    title = stripped.lstrip("#").strip()
                    continue
                if not stripped.startswith(("![", "[![", "---", "```")):
                    paragraphs.append(stripped)
                    if len(" ".join(paragraphs)) >= 220:
                        break
            desc = " ".join(paragraphs)[:240] if paragraphs else None
            return title, desc, text
    return None, None, ""


def _inspect_notebook(nb_path: Path) -> dict[str, Any]:
    raw = json.loads(nb_path.read_text(encoding="utf-8", errors="replace"))
    cells = raw.get("cells", [])
    title = None
    markdown_preview: list[str] = []
    code_cells: list[dict[str, Any]] = []

    for cell in cells:
        ctype = cell.get("cell_type")
        source = "".join(cell.get("source", [])) if isinstance(cell.get("source"), list) else str(cell.get("source", ""))
        if ctype == "markdown":
            for line in source.splitlines():
                s = line.strip()
                if s.startswith("#") and title is None:
                    title = s.lstrip("#").strip()
                elif s and len(markdown_preview) < 3:
                    markdown_preview.append(s)
        elif ctype == "code" and len(code_cells) < 12:
            outputs_text = []
            for out in cell.get("outputs", [])[:3]:
                if "text" in out:
                    t = "".join(out["text"]) if isinstance(out["text"], list) else str(out["text"])
                    outputs_text.append(t[:400])
                elif "data" in out and "text/plain" in out["data"]:
                    t = "".join(out["data"]["text/plain"]) if isinstance(out["data"]["text/plain"], list) else str(out["data"]["text/plain"])
                    outputs_text.append(t[:400])
            code_cells.append({"source": source[:1200], "outputs": outputs_text})

    return {
        "file": nb_path.name,
        "title": title,
        "summary": " ".join(markdown_preview)[:240] if markdown_preview else None,
        "total_cells": len(cells),
        "code_cells": code_cells,
    }


def _find_first(folder: Path, patterns: tuple[str, ...]) -> Path | None:
    for pattern in patterns:
        matches = sorted(folder.rglob(pattern))
        for match in matches:
            if not any(part in IGNORE_DIRS for part in match.relative_to(folder).parts):
                return match
    return None


def _detect_onnx_metadata(onnx_path: Path, config: dict[str, Any]) -> dict[str, Any]:
    info: dict[str, Any] = {
        "input_mode": config.get("input_mode") or "image",
        "input_names": [],
        "output_names": [],
        "input_shape": [],
    }
    if ort is None:
        return info

    try:
        sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
        inputs = sess.get_inputs()
        outputs = sess.get_outputs()
        info["input_names"] = [i.name for i in inputs]
        info["output_names"] = [o.name for o in outputs]
        if inputs:
            shape = inputs[0].shape
            info["input_shape"] = shape
            if len(shape) == 4:
                info["input_mode"] = config.get("input_mode") or "image"
            elif len(shape) == 2:
                info["input_mode"] = config.get("input_mode") or "tabular"
                if isinstance(shape[1], int):
                    info["num_features"] = shape[1]
    except Exception as exc:
        info["inspection_error"] = str(exc)

    return info


def _detect_sklearn_metadata(model_path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {"input_mode": "tabular", "features": [], "classes": []}
    try:
        model = joblib.load(model_path)
        if hasattr(model, "feature_names_in_"):
            info["features"] = [str(f) for f in model.feature_names_in_]
        elif hasattr(model, "n_features_in_"):
            info["features"] = [f"feature_{i + 1}" for i in range(int(model.n_features_in_))]
        if hasattr(model, "classes_"):
            info["classes"] = [str(c) for c in model.classes_]
    except Exception as exc:
        info["inspection_error"] = str(exc)
    return info


def _build_project_record(
    folder: Path,
    repo_root: Path,
    repo_slug: str,
    branch: str,
    source_label: str = "github",
) -> dict[str, Any] | None:
    rel_path = folder.relative_to(repo_root)
    rel_posix = "" if rel_path == Path(".") else rel_path.as_posix()
    raw_id = rel_posix if rel_posix else repo_slug.split("/")[-1]
    project_id = _slugify(raw_id)

    manifest: dict[str, Any] = {}
    manifest_path = folder / "project.json"
    if manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}

    readme_title, readme_desc, readme_md = _read_readme_summary(folder)
    onnx_file = _find_first(folder, ("*.onnx",))
    labels_file = _find_first(folder, ("labels.json", "*labels*.json"))
    sklearn_file = _find_first(folder, ("*.joblib", "*.pkl"))
    py_runner = _find_first(folder, ("predict.py", "inference.py", "runner.py"))
    app_entry = _find_first(folder, ("app.py", "main.py", "streamlit_app.py"))
    notebook_file = _find_first(folder, ("*.ipynb",))

    all_files = [
        p.relative_to(folder).as_posix()
        for p in sorted(folder.rglob("*"))
        if p.is_file() and not any(part in IGNORE_DIRS for part in p.relative_to(folder).parts)
    ]
    if not all_files:
        return None

    labels: list[str] = manifest.get("labels", []) if isinstance(manifest.get("labels"), list) else []
    if not labels and labels_file and labels_file.is_file():
        try:
            parsed = json.loads(labels_file.read_text(encoding="utf-8"))
            if isinstance(parsed, list):
                labels = [str(x) for x in parsed]
            elif isinstance(parsed, dict) and isinstance(parsed.get("labels"), list):
                labels = [str(x) for x in parsed["labels"]]
            elif isinstance(parsed, dict):
                labels = [str(v) for v in parsed.values()]
        except Exception:
            pass

    config: dict[str, Any] = dict(manifest.get("config", {})) if isinstance(manifest.get("config"), dict) else {}
    config.setdefault("width", 224)
    config.setdefault("height", 224)
    config.setdefault("layout", "NCHW")
    config.setdefault("output", "softmax")
    config.setdefault("pixelScale", 1 / 255)
    config.setdefault("channels", "RGB")
    config.setdefault("mean", [0, 0, 0])
    config.setdefault("std", [1, 1, 1])

    known = describe_known_project(folder, project_id)
    runner_key = None
    fields: list[dict[str, Any]] = []
    schema: dict[str, Any] = {}
    notebook_preview = None
    runnable = False

    if known:
        runner_type = known["runner_type"]
        runner_key = known["runner_key"]
        input_mode = known["input_mode"]
        runnable = known["runnable"]
        fields = known["fields"]
        name = manifest.get("name") or known["name"]
        description = manifest.get("description") or known["description"]
    else:
        runner_type = "source"
        input_mode = manifest.get("input_mode") or "inspect"
        if onnx_file:
            runner_type = "onnx"
            schema = _detect_onnx_metadata(onnx_file, config)
            input_mode = schema.get("input_mode", "image")
            runnable = True
        elif py_runner:
            runner_type = "python-module"
            input_mode = manifest.get("input_mode") or "json"
            schema = {"entry": py_runner.relative_to(folder).as_posix()}
            runnable = True
        elif sklearn_file:
            runner_type = "sklearn"
            schema = _detect_sklearn_metadata(sklearn_file)
            input_mode = "tabular"
            runnable = True
            if not labels and schema.get("classes"):
                labels = schema["classes"]
        elif notebook_file:
            runner_type = "notebook"
            input_mode = "notebook"
        elif app_entry:
            runner_type = "python-app"
            input_mode = "inspect"
            schema = {"entry": app_entry.relative_to(folder).as_posix()}

        name = manifest.get("name") or readme_title or _prettify_name(folder.name if rel_posix else repo_slug.split("/")[-1])
        description = manifest.get("description") or readme_desc or f"Synced from {repo_slug} ({len(all_files)} files)."

    if notebook_file:
        try:
            notebook_preview = _inspect_notebook(notebook_file)
        except Exception:
            notebook_preview = None

    github_url = (
        f"https://github.com/{repo_slug}/tree/{branch}/{urllib.parse.quote(rel_posix)}"
        if rel_posix
        else f"https://github.com/{repo_slug}"
    )

    real_ui = detect_real_ui(project_id, folder)

    return {
        "id": project_id,
        "name": name,
        "description": description,
        "type": manifest.get("type") or runner_type,
        "runner_type": runner_type,
        "runner_key": runner_key,
        "input_mode": input_mode,
        "fields": fields,
        "runnable": runnable,
        "real_ui": real_ui,
        "source": source_label,
        "repo": repo_slug,
        "github_url": github_url,
        "folder_path": str(folder),
        "onnx_path": str(onnx_file) if onnx_file else None,
        "sklearn_path": str(sklearn_file) if sklearn_file else None,
        "py_runner_path": str(py_runner) if py_runner else None,
        "labels": labels,
        "config": config,
        "schema": schema,
        "files": all_files[:60],
        "readme": readme_md[:6000],
        "notebook": notebook_preview,
    }


def _discover_projects_in_repo(repo_dir: Path, repo_slug: str, branch: str, source_label: str = "github") -> list[dict[str, Any]]:
    if not repo_dir.exists():
        return []

    discovered: list[dict[str, Any]] = []
    subdirs = [
        d for d in sorted(repo_dir.iterdir())
        if d.is_dir() and d.name not in IGNORE_DIRS and not d.name.startswith(".")
    ]
    for subdir in subdirs:
        record = _build_project_record(subdir, repo_dir, repo_slug, branch, source_label)
        if record:
            discovered.append(record)
    return discovered


def _sync_github_selective(client: httpx.Client, repo_slug: str, branch: str, target_dir: Path) -> int:
    """Selectively download project files via GitHub Contents API, skipping heavy binaries/datasets."""
    downloaded = 0
    headers = _github_headers()

    def walk(api_path: str = "", depth: int = 0) -> None:
        nonlocal downloaded
        if depth > 4:
            return
        url = f"https://api.github.com/repos/{repo_slug}/contents/{urllib.parse.quote(api_path)}"
        resp = client.get(url, params={"ref": branch}, headers=headers)
        if resp.status_code != 200:
            return
        items = resp.json()
        if not isinstance(items, list):
            return

        for item in items:
            name = item.get("name", "")
            itype = item.get("type", "")
            rel_path = item.get("path", "")
            size = int(item.get("size", 0) or 0)

            if itype == "dir":
                if name in IGNORE_DIRS or name.startswith("."):
                    continue
                walk(rel_path, depth + 1)
            elif itype == "file":
                ext = Path(name).suffix.lower()
                if ext in SKIP_DOWNLOAD_EXTS or size > MAX_SYNC_FILE_BYTES:
                    continue
                dest = (target_dir / rel_path).resolve()
                if not str(dest).startswith(str(target_dir.resolve())):
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                dl_url = item.get("download_url")
                if not dl_url:
                    continue
                file_resp = client.get(dl_url, headers=headers)
                if file_resp.status_code == 200:
                    dest.write_bytes(file_resp.content)
                    downloaded += 1

    if target_dir.exists():
        shutil.rmtree(target_dir, ignore_errors=True)
    target_dir.mkdir(parents=True, exist_ok=True)
    walk("", 0)
    return downloaded


def _git_clone_selective(repo_slug: str, branch: str, target_dir: Path) -> str | None:
    """Use git with blob size filter when git is available (e.g. inside Docker/HF Spaces)."""
    git_bin = shutil.which("git")
    if not git_bin:
        return None

    remote_url = (
        f"https://x-access-token:{GITHUB_TOKEN}@github.com/{repo_slug}.git"
        if GITHUB_TOKEN
        else f"https://github.com/{repo_slug}.git"
    )
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    tmp_dir = target_dir.with_name(target_dir.name + "_tmp")
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir, ignore_errors=True)

    try:
        subprocess.run(
            [
                git_bin,
                "clone",
                "--depth",
                "1",
                "--filter=blob:limit=20m",
                "--branch",
                branch,
                remote_url,
                str(tmp_dir),
            ],
            check=True,
            capture_output=True,
            text=True,
            env=env,
            timeout=120,
        )
        res = subprocess.run(
            [git_bin, "-C", str(tmp_dir), "rev-parse", "--short", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        sha = res.stdout.strip()
        if target_dir.exists():
            shutil.rmtree(target_dir, ignore_errors=True)
        tmp_dir.rename(target_dir)
        return sha
    except Exception:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return None


def _sync_github_web_tree(client: httpx.Client, repo_slug: str, branch: str, target_dir: Path) -> int:
    """Selectively sync public repository files via GitHub web JSON tree + raw.githubusercontent.com.

    Avoids both the 60/hr unauthenticated api.github.com limit and downloading giant dataset zips.
    """
    downloaded = 0
    web_headers = {"Accept": "application/json", "User-Agent": "Mozilla/5.0"}

    def walk(rel_dir: str = "", depth: int = 0) -> None:
        nonlocal downloaded
        if depth > 4:
            return
        quoted_dir = urllib.parse.quote(rel_dir)
        url = f"https://github.com/{repo_slug}/tree/{branch}" + (f"/{quoted_dir}" if quoted_dir else "")
        resp = client.get(url, headers=web_headers)
        if resp.status_code != 200 or "application/json" not in resp.headers.get("content-type", ""):
            return

        payload = resp.json().get("payload", {})
        items = (
            payload.get("codeViewTreeRoute", {}).get("tree", {}).get("items")
            or payload.get("tree", {}).get("items")
            or []
        )

        for item in items:
            itype = item.get("contentType", "")
            rel_path = item.get("path", "")
            if not rel_path:
                continue
            parts = Path(rel_path).parts
            if any(p in IGNORE_DIRS or p.startswith(".") for p in (parts if itype == "directory" else parts[:-1])):
                continue

            if itype == "directory":
                walk(rel_path, depth + 1)
            elif itype == "file":
                ext = Path(rel_path).suffix.lower()
                if ext in SKIP_DOWNLOAD_EXTS:
                    continue
                raw_url = f"https://raw.githubusercontent.com/{repo_slug}/{branch}/{urllib.parse.quote(rel_path)}"
                head_r = client.head(raw_url)
                cl = int(head_r.headers.get("content-length", "0") or "0")
                if cl > MAX_SYNC_FILE_BYTES:
                    continue
                file_r = client.get(raw_url)
                if file_r.status_code == 200 and len(file_r.content) <= MAX_SYNC_FILE_BYTES:
                    dest = (target_dir / rel_path).resolve()
                    if str(dest).startswith(str(target_dir.resolve())):
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(file_r.content)
                        downloaded += 1

    tmp_dir = target_dir.with_name(target_dir.name + "_web_tmp")
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir, ignore_errors=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    orig_target = target_dir
    try:
        # Walk into tmp_dir first, then swap atomically
        target_dir = tmp_dir
        walk("", 0)
        if downloaded == 0:
            raise RuntimeError("No files downloaded from GitHub web tree.")
        if orig_target.exists():
            shutil.rmtree(orig_target, ignore_errors=True)
        tmp_dir.rename(orig_target)
        return downloaded
    except Exception:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise


def sync_github_repository(force: bool = True) -> dict[str, Any]:
    """Check GitHub repository connectivity, sync project files cleanly, and discover projects."""
    STATE["onnx_sessions"].clear()
    STATE["sklearn_models"].clear()

    repo_slug = GITHUB_REPO
    status: dict[str, Any] = {
        "repo": repo_slug,
        "repo_url": f"https://github.com/{repo_slug}",
        "connected": False,
        "http_status": None,
        "branch": GITHUB_BRANCH or None,
        "commit_sha": None,
        "last_synced": datetime.now(timezone.utc).isoformat(),
        "project_count": 0,
        "error": None,
    }

    projects: list[dict[str, Any]] = []
    target_dir = REPO_CACHE_DIR / _slugify(repo_slug)

    # Check if portfolio files were copied straight into the shahzaib-portfolio repo root
    local_sibling_projects = _discover_projects_in_repo(BASE_DIR, repo_slug, GITHUB_BRANCH or "main", "local-repo")
    if local_sibling_projects:
        projects.extend(local_sibling_projects)
        status["connected"] = True
        status["http_status"] = 200
        status["branch"] = GITHUB_BRANCH or "main"

    if not local_sibling_projects and not force and target_dir.exists():
        cached_projects = _discover_projects_in_repo(target_dir, repo_slug, GITHUB_BRANCH or "main", "github-cache")
        if cached_projects:
            projects.extend(cached_projects)
            status["connected"] = True
            status["http_status"] = 200
            status["branch"] = GITHUB_BRANCH or "main"

    if not local_sibling_projects and (force or not projects):
        try:
            with httpx.Client(follow_redirects=True, timeout=30.0) as client:
                branch = GITHUB_BRANCH or "main"
                api_resp = client.get(f"https://api.github.com/repos/{repo_slug}", headers=_github_headers())
                status["http_status"] = api_resp.status_code

                if api_resp.status_code == 200:
                    meta = api_resp.json()
                    branch = GITHUB_BRANCH or meta.get("default_branch", "main")
                    status["branch"] = branch
                    status["connected"] = True

                    c_resp = client.get(
                        f"https://api.github.com/repos/{repo_slug}/commits/{branch}",
                        headers=_github_headers(),
                    )
                    if c_resp.status_code == 200:
                        status["commit_sha"] = c_resp.json().get("sha", "")[:7] or None

                    if GITHUB_TOKEN:
                        _sync_github_selective(client, repo_slug, branch, target_dir)
                    else:
                        try:
                            _sync_github_web_tree(client, repo_slug, branch, target_dir)
                        except Exception:
                            sha = _git_clone_selective(repo_slug, branch, target_dir)
                            if sha:
                                status["commit_sha"] = status["commit_sha"] or sha

                    projects = _discover_projects_in_repo(target_dir, repo_slug, branch, "github")

                elif api_resp.status_code == 403 and not GITHUB_TOKEN:
                    # Fallback to GitHub web tree when unauthenticated api.github.com is rate-limited
                    for candidate_branch in ([GITHUB_BRANCH] if GITHUB_BRANCH else ["main", "master"]):
                        try:
                            _sync_github_web_tree(client, repo_slug, candidate_branch, target_dir)
                            status["branch"] = candidate_branch
                            status["connected"] = True
                            status["http_status"] = 200
                            projects = _discover_projects_in_repo(target_dir, repo_slug, candidate_branch, "github")
                            break
                        except Exception:
                            sha = _git_clone_selective(repo_slug, candidate_branch, target_dir)
                            if sha:
                                status["commit_sha"] = sha
                                status["branch"] = candidate_branch
                                status["connected"] = True
                                status["http_status"] = 200
                                projects = _discover_projects_in_repo(target_dir, repo_slug, candidate_branch, "github")
                                break
                            continue
                    if not status["connected"]:
                        if target_dir.exists():
                            projects = _discover_projects_in_repo(target_dir, repo_slug, status["branch"] or "main", "github-cache")
                        status["error"] = (
                            f"GitHub API returned HTTP 403 and web sync failed for '{repo_slug}'."
                        )
                elif api_resp.status_code == 404:
                    status["error"] = (
                        f"Repository '{repo_slug}' returned HTTP 404 (Not Found or Private). "
                        "Make the repository public on GitHub or set GITHUB_TOKEN in your environment / Hugging Face Space Secrets."
                    )
                else:
                    status["error"] = f"GitHub API returned HTTP {api_resp.status_code}."
        except Exception as exc:
            if target_dir.exists():
                projects = _discover_projects_in_repo(target_dir, repo_slug, status["branch"] or "main", "github-cache")
            status["error"] = f"Failed to sync GitHub: {exc}"

    if LOCAL_PROJECTS_DIR.is_dir():
        for folder in sorted(LOCAL_PROJECTS_DIR.iterdir()):
            if folder.is_dir() and folder.name not in IGNORE_DIRS:
                rec = _build_project_record(folder, LOCAL_PROJECTS_DIR, repo_slug, status["branch"] or "main", "local")
                if rec:
                    projects.append(rec)

    status["project_count"] = len(projects)
    status["syncing"] = False
    STATE["github_status"] = status
    STATE["projects"] = projects
    return status


def _public_project_view(p: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": p["id"],
        "name": p["name"],
        "description": p["description"],
        "type": p["type"],
        "runner_type": p["runner_type"],
        "input_mode": p["input_mode"],
        "fields": p.get("fields", []),
        "runnable": p["runnable"],
        "has_real_ui": bool(p.get("real_ui")),
        "real_ui_kind": p["real_ui"]["kind"] if p.get("real_ui") else None,
        "source": p["source"],
        "repo": p["repo"],
        "github_url": p["github_url"],
        "labels": p["labels"],
        "config": p["config"],
        "schema": p["schema"],
        "files": p["files"],
        "readme": p["readme"],
        "notebook": p["notebook"],
    }


def _find_project(project_id: str) -> dict[str, Any]:
    for p in STATE["projects"]:
        if p["id"] == project_id:
            return p
    raise HTTPException(status_code=404, detail=f"Project '{project_id}' not found.")


def _preprocess_image(image_bytes: bytes, cfg: dict[str, Any]) -> np.ndarray:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    width = int(cfg.get("width", 224))
    height = int(cfg.get("height", 224))
    img = img.resize((width, height), Image.Resampling.BILINEAR)

    arr = np.asarray(img, dtype=np.float32)
    if cfg.get("channels", "RGB").upper() == "BGR":
        arr = arr[:, :, ::-1]

    scale = float(cfg.get("pixelScale", 1.0 / 255.0))
    mean = np.array(cfg.get("mean", [0.0, 0.0, 0.0]), dtype=np.float32)
    std = np.array(cfg.get("std", [1.0, 1.0, 1.0]), dtype=np.float32)
    std = np.where(std == 0, 1.0, std)

    arr = (arr * scale - mean) / std
    if cfg.get("layout", "NCHW").upper() == "NCHW":
        arr = np.transpose(arr, (2, 0, 1))
    return np.expand_dims(arr, axis=0).astype(np.float32)


def _postprocess_scores(values: np.ndarray, output_mode: str, labels: list[str]) -> list[dict[str, Any]]:
    flat = values.astype(np.float64).ravel()
    if output_mode == "sigmoid":
        if flat.size == 1 and len(labels) >= 2:
            p = float(1.0 / (1.0 + np.exp(-flat[0])))
            probs = np.array([1.0 - p, p])
        else:
            probs = 1.0 / (1.0 + np.exp(-flat))
    elif output_mode == "raw":
        probs = flat
    else:
        shifted = flat - np.max(flat)
        exps = np.exp(shifted)
        probs = exps / (np.sum(exps) or 1.0)

    resolved_labels = labels if labels else [f"Class {i + 1}" for i in range(len(probs))]
    rows = [
        {
            "label": resolved_labels[i] if i < len(resolved_labels) else f"Class {i + 1}",
            "score": float(probs[i]),
        }
        for i in range(len(probs))
    ]
    rows.sort(key=lambda r: r["score"], reverse=True)
    return rows


def _run_onnx_project(project: dict[str, Any], image_bytes: bytes | None, json_payload: Any) -> dict[str, Any]:
    if ort is None:
        raise HTTPException(status_code=500, detail="onnxruntime is not installed on the backend.")

    onnx_path = project.get("onnx_path")
    if not onnx_path:
        raise HTTPException(status_code=400, detail="Project has no ONNX model file.")

    session = STATE["onnx_sessions"].get(project["id"])
    if session is None:
        session = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])
        STATE["onnx_sessions"][project["id"]] = session

    input_name = session.get_inputs()[0].name
    output_name = session.get_outputs()[0].name

    if image_bytes is not None:
        tensor = _preprocess_image(image_bytes, project["config"])
    elif json_payload is not None:
        features = json_payload.get("features") if isinstance(json_payload, dict) else json_payload
        tensor = np.array(features, dtype=np.float32)
        if tensor.ndim == 1:
            tensor = np.expand_dims(tensor, axis=0)
    else:
        raise HTTPException(status_code=400, detail="Provide an image file or JSON features payload.")

    t0 = time.perf_counter()
    output = session.run([output_name], {input_name: tensor})[0]
    ms = round((time.perf_counter() - t0) * 1000)
    rows = _postprocess_scores(np.asarray(output), project["config"].get("output", "softmax"), project["labels"])

    return {
        "project_id": project["id"],
        "project_name": project["name"],
        "runtime": "Python Backend (ONNX Runtime)",
        "output_name": output_name,
        "inference_ms": ms,
        "predictions": rows,
        "top_prediction": rows[0] if rows else None,
    }


def _run_sklearn_project(project: dict[str, Any], json_payload: Any) -> dict[str, Any]:
    model_path = project.get("sklearn_path")
    if not model_path:
        raise HTTPException(status_code=400, detail="Project has no scikit-learn model file.")

    model = STATE["sklearn_models"].get(project["id"])
    if model is None:
        model = joblib.load(model_path)
        STATE["sklearn_models"][project["id"]] = model

    if isinstance(json_payload, dict):
        if "features" in json_payload:
            vec = json_payload["features"]
        else:
            feature_names = project.get("schema", {}).get("features", [])
            vec = [float(json_payload[k]) for k in feature_names] if feature_names else list(json_payload.values())
    elif isinstance(json_payload, list):
        vec = json_payload
    else:
        raise HTTPException(status_code=400, detail="Provide numeric features as JSON.")

    x = np.array([vec], dtype=np.float64)
    t0 = time.perf_counter()
    pred = model.predict(x)
    ms = round((time.perf_counter() - t0) * 1000)

    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(x)[0]
        labels = project.get("labels") or [f"Class {i}" for i in range(len(probs))]
        predictions = sorted(
            [{"label": str(labels[i]), "score": float(probs[i])} for i in range(len(probs))],
            key=lambda r: r["score"],
            reverse=True,
        )
    else:
        predictions = [{"label": str(pred[0]), "score": 1.0}]

    return {
        "project_id": project["id"],
        "project_name": project["name"],
        "runtime": "Python Backend (Scikit-Learn)",
        "inference_ms": ms,
        "raw_prediction": pred[0].item() if hasattr(pred[0], "item") else pred[0],
        "predictions": predictions,
        "top_prediction": predictions[0] if predictions else None,
    }


def _run_python_module_project(project: dict[str, Any], image_bytes: bytes | None, json_payload: Any) -> dict[str, Any]:
    runner_path = Path(project["py_runner_path"])
    folder_path = str(runner_path.parent)
    if folder_path not in sys.path:
        sys.path.insert(0, folder_path)

    spec = importlib.util.spec_from_file_location(f"gh_project_{project['id']}", str(runner_path))
    if spec is None or spec.loader is None:
        raise HTTPException(status_code=500, detail="Could not load Python runner module.")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    fn = getattr(module, "predict", None) or getattr(module, "run", None) or getattr(module, "infer", None)
    if not callable(fn):
        raise HTTPException(
            status_code=400,
            detail=f"{runner_path.name} does not expose a callable predict(data), run(data), or infer(data) function.",
        )

    t0 = time.perf_counter()
    result = fn(image_bytes if image_bytes is not None else json_payload)
    ms = round((time.perf_counter() - t0) * 1000)

    return {
        "project_id": project["id"],
        "project_name": project["name"],
        "runtime": f"Python Backend ({runner_path.name})",
        "inference_ms": ms,
        "result": result,
    }


def _dispatch_prediction(project: dict[str, Any], image_bytes: bytes | None, json_payload: Any) -> dict[str, Any]:
    if project.get("runner_key"):
        try:
            return execute_known_runner(project, image_bytes, json_payload if isinstance(json_payload, dict) else {})
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Execution failed: {exc}") from exc

    runner_type = project["runner_type"]
    if runner_type == "onnx":
        return _run_onnx_project(project, image_bytes, json_payload)
    if runner_type == "sklearn":
        return _run_sklearn_project(project, json_payload)
    if runner_type == "python-module":
        return _run_python_module_project(project, image_bytes, json_payload)

    raise HTTPException(
        status_code=400,
        detail=f"Project '{project['name']}' is of type '{runner_type}' and has no live prediction entrypoint.",
    )


APP_MANAGER = AppProcessManager()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    REPO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    # Discover local/cached projects immediately without blocking port binding; refresh in background if needed
    local_found = _discover_projects_in_repo(BASE_DIR, GITHUB_REPO, GITHUB_BRANCH or "main", "local-repo")
    target_dir = REPO_CACHE_DIR / _slugify(GITHUB_REPO)
    if local_found:
        STATE["projects"] = local_found
        STATE["github_status"].update({
            "connected": True,
            "http_status": 200,
            "branch": GITHUB_BRANCH or "main",
            "project_count": len(local_found),
            "syncing": False,
        })
    elif target_dir.exists():
        cached = _discover_projects_in_repo(target_dir, GITHUB_REPO, GITHUB_BRANCH or "main", "github-cache")
        if cached:
            STATE["projects"] = cached
            STATE["github_status"].update({
                "connected": True,
                "http_status": 200,
                "branch": GITHUB_BRANCH or "main",
                "project_count": len(cached),
                "syncing": False,
            })

    sync_task = None
    if not STATE["projects"]:
        STATE["github_status"]["syncing"] = True
        sync_task = asyncio.create_task(asyncio.to_thread(sync_github_repository, False))

    try:
        yield
    finally:
        if sync_task and not sync_task.done():
            sync_task.cancel()
        APP_MANAGER.stop_all()


app = FastAPI(
    title="Shahzaib Arain Portfolio API",
    description="Python FastAPI backend powering live GitHub-connected AI/ML projects.",
    version="1.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

if (STATIC_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(STATIC_DIR / "assets")), name="assets")


@app.get("/", response_class=HTMLResponse)
async def serve_index():
    index_file = STATIC_DIR / "index.html"
    if not index_file.is_file():
        raise HTTPException(status_code=404, detail="static/index.html not found.")
    return FileResponse(index_file)


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "github_repo": GITHUB_REPO,
        "github_connected": STATE["github_status"]["connected"],
        "project_count": len(STATE["projects"]),
    }


@app.get("/api/github/status")
async def github_status():
    return STATE["github_status"]


@app.post("/api/github/sync")
async def github_sync():
    status = sync_github_repository()
    return {
        "status": status,
        "projects": [_public_project_view(p) for p in STATE["projects"]],
    }


@app.get("/api/projects")
async def list_projects():
    return {
        "github": STATE["github_status"],
        "projects": [_public_project_view(p) for p in STATE["projects"]],
    }


@app.get("/api/projects/{project_id}")
async def get_project(project_id: str):
    return _public_project_view(_find_project(project_id))


@app.post("/api/projects/{project_id}/predict")
async def predict_project(
    project_id: str,
    file: UploadFile | None = File(default=None),
    payload: str | None = Form(default=None),
):
    project = _find_project(project_id)
    image_bytes = await file.read() if file is not None else None

    json_payload: Any = None
    if payload:
        try:
            json_payload = json.loads(payload)
        except json.JSONDecodeError:
            json_payload = {"text": payload}

    return JSONResponse(_dispatch_prediction(project, image_bytes, json_payload))


@app.post("/api/projects/{project_id}/predict-json")
async def predict_project_json(project_id: str, body: dict[str, Any]):
    project = _find_project(project_id)
    return JSONResponse(_dispatch_prediction(project, None, body))


@app.post("/api/contact")
async def submit_contact(contact: ContactRequest):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "name": contact.name.strip(),
        "email": contact.email,
        "message": contact.message.strip(),
    }
    with open(DATA_DIR / "messages.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return {"ok": True, "message": "Message received and saved by the Python backend."}


# ---------------------------------------------------------------------------
# POWER BI PROJECTS MANAGEMENT (saved in static/assets/powerbi/)
# ---------------------------------------------------------------------------

POWERBI_DIR = STATIC_DIR / "assets" / "powerbi"
POWERBI_MANIFEST = POWERBI_DIR / "projects.json"


def _load_powerbi_projects() -> list[dict[str, Any]]:
    if not POWERBI_MANIFEST.is_file():
        return []
    try:
        data = json.loads(POWERBI_MANIFEST.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_powerbi_projects(items: list[dict[str, Any]]) -> None:
    POWERBI_DIR.mkdir(parents=True, exist_ok=True)
    POWERBI_MANIFEST.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


@app.get("/api/powerbi")
async def list_powerbi_projects():
    return {"projects": _load_powerbi_projects()}


@app.post("/api/powerbi")
async def add_powerbi_project(
    title: str = Form(...),
    category: str = Form("Power BI / Data Analytics"),
    description: str = Form(""),
    link: str = Form(""),
    image: UploadFile | None = File(default=None),
):
    clean_title = title.strip()
    if not clean_title:
        raise HTTPException(status_code=400, detail="Project title is required.")

    POWERBI_DIR.mkdir(parents=True, exist_ok=True)
    item_id = f"{_slugify(clean_title)}-{int(time.time())}"
    image_url = ""
    if image is not None and image.filename:
        ext = Path(image.filename).suffix.lower()
        if ext not in {".png", ".jpg", ".jpeg", ".webp"}:
            raise HTTPException(status_code=400, detail="Only PNG, JPG, JPEG, or WEBP images are supported.")
        filename = f"{item_id}{ext}"
        dest = POWERBI_DIR / filename
        dest.write_bytes(await image.read())
        image_url = f"/assets/powerbi/{filename}"

    items = _load_powerbi_projects()
    record = {
        "id": item_id,
        "title": clean_title,
        "category": category.strip() or "Power BI / Data Analytics",
        "description": description.strip(),
        "image": image_url,
        "link": link.strip(),
    }
    items.insert(0, record)
    _save_powerbi_projects(items)
    return {"ok": True, "project": record, "projects": items}


@app.delete("/api/powerbi/{item_id}")
async def delete_powerbi_project(item_id: str):
    items = _load_powerbi_projects()
    kept = []
    removed = None
    for item in items:
        if item.get("id") == item_id:
            removed = item
        else:
            kept.append(item)
    if removed is None:
        raise HTTPException(status_code=404, detail="Power BI project not found.")
    img_path = removed.get("image", "")
    if img_path.startswith("/assets/powerbi/"):
        file_on_disk = POWERBI_DIR / Path(img_path).name
        if file_on_disk.is_file():
            file_on_disk.unlink(missing_ok=True)
    _save_powerbi_projects(kept)
    return {"ok": True, "projects": kept}


# ---------------------------------------------------------------------------
# REAL PROJECT UI LAUNCHER & REVERSE PROXY (/apps/{project_id}/...)
# ---------------------------------------------------------------------------

@app.get("/api/apps")
async def list_running_apps():
    return {
        pid: {"kind": info["kind"], "port": info["port"], "url": f"/apps/{pid}/"}
        for pid, info in APP_MANAGER.running.items()
        if info["proc"].poll() is None
    }


@app.post("/api/apps/{project_id}/start")
async def start_real_app(project_id: str):
    project = _find_project(project_id)
    try:
        info = await asyncio.to_thread(APP_MANAGER.start_app, project)
        return JSONResponse(info)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to launch app UI: {exc}") from exc


@app.post("/api/apps/{project_id}/stop")
async def stop_real_app(project_id: str):
    stopped = APP_MANAGER.stop_app(project_id)
    return {"project_id": project_id, "stopped": stopped}


def _serve_react_dist(project: dict[str, Any], rest_of_path: str) -> Response:
    dist_dir = Path(project["real_ui"]["entry"])
    rel = rest_of_path.lstrip("/") or "index.html"
    target = (dist_dir / rel).resolve()
    if not str(target).startswith(str(dist_dir.resolve())) or not target.is_file():
        target = dist_dir / "index.html"

    if target.name == "index.html":
        html = target.read_text(encoding="utf-8", errors="replace")
        html = html.replace('src="/bundle.js"', 'src="/apps/competition/bundle.js"')
        html = html.replace('src="bundle.js"', 'src="/apps/competition/bundle.js"')
        bridge_script = (
            "<script>"
            "(function(){const origFetch=window.fetch;"
            "window.fetch=function(url,opts){"
            "if(typeof url==='string'&&url.includes('127.0.0.1:5000/predict')){"
            "return origFetch('/api/projects/competition/predict-json',opts);"
            "}"
            "return origFetch.apply(this,arguments);"
            "};})();"
            "</script>"
        )
        html = html.replace("</head>", bridge_script + "</head>")
        return HTMLResponse(html)

    return FileResponse(target)


@app.api_route("/apps/{project_id}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
@app.api_route("/apps/{project_id}/{rest_of_path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
async def proxy_real_app_http(project_id: str, request: Request, rest_of_path: str = ""):
    project = _find_project(project_id)
    ui_info = project.get("real_ui")
    if not ui_info:
        raise HTTPException(status_code=404, detail="Project has no embedded UI.")

    if ui_info["kind"] == "react":
        return _serve_react_dist(project, rest_of_path)

    info = APP_MANAGER.get_running_info(project_id)
    if info is None:
        started = await asyncio.to_thread(APP_MANAGER.start_app, project)
        port = started["port"]
        kind = started["kind"]
    else:
        port = info["port"]
        kind = info["kind"]

    query = f"?{request.url.query}" if request.url.query else ""
    path_suffix = f"/{rest_of_path}" if rest_of_path else "/"
    prefix = f"/apps/{project_id}" if kind == "streamlit" else ""
    target_url = f"http://127.0.0.1:{port}{prefix}{path_suffix}{query}"

    headers = {
        k: v
        for k, v in request.headers.items()
        if k.lower() not in {"host", "content-length", "connection", "accept-encoding"}
    }
    body = await request.body()

    async with httpx.AsyncClient(follow_redirects=False, timeout=120.0) as client:
        upstream = await client.request(request.method, target_url, headers=headers, content=body)

    excluded = {"content-encoding", "transfer-encoding", "connection", "content-length", "x-frame-options"}
    resp_headers = {k: v for k, v in upstream.headers.items() if k.lower() not in excluded}
    if "location" in resp_headers:
        loc = resp_headers["location"]
        local_origin = f"http://127.0.0.1:{port}"
        if loc.startswith(local_origin):
            loc = loc[len(local_origin):]
            if kind == "gradio" and not loc.startswith(f"/apps/{project_id}"):
                loc = f"/apps/{project_id}{loc}"
            resp_headers["location"] = loc
    return Response(content=upstream.content, status_code=upstream.status_code, headers=resp_headers)


@app.websocket("/apps/{project_id}/{rest_of_path:path}")
async def proxy_real_app_ws(websocket: WebSocket, project_id: str, rest_of_path: str = ""):
    info = APP_MANAGER.get_running_info(project_id)
    if info is None:
        await websocket.close(code=1013)
        return

    port = info["port"]
    kind = info["kind"]
    query = f"?{websocket.url.query}" if websocket.url.query else ""
    prefix = f"/apps/{project_id}" if kind == "streamlit" else ""
    ws_url = f"ws://127.0.0.1:{port}{prefix}/{rest_of_path}{query}"
    subprotocols = websocket.headers.get("sec-websocket-protocol")
    selected_sub = subprotocols.split(",")[0].strip() if subprotocols else None
    await websocket.accept(subprotocol=selected_sub)

    try:
        async with websockets.connect(
            ws_url,
            subprotocols=[selected_sub] if selected_sub else None,
            max_size=None,
        ) as upstream_ws:
            async def client_to_upstream():
                try:
                    while True:
                        msg = await websocket.receive()
                        if msg.get("type") == "websocket.disconnect":
                            break
                        if msg.get("text") is not None:
                            await upstream_ws.send(msg["text"])
                        elif msg.get("bytes") is not None:
                            await upstream_ws.send(msg["bytes"])
                except WebSocketDisconnect:
                    pass

            async def upstream_to_client():
                try:
                    async for data in upstream_ws:
                        if isinstance(data, bytes):
                            await websocket.send_bytes(data)
                        else:
                            await websocket.send_text(data)
                except Exception:
                    pass

            t1 = asyncio.create_task(client_to_upstream())
            t2 = asyncio.create_task(upstream_to_client())
            done, pending = await asyncio.wait({t1, t2}, return_when=asyncio.FIRST_COMPLETED)
            for task in pending:
                task.cancel()
    except Exception:
        try:
            await websocket.close()
        except Exception:
            pass


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "7860"))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=False)
