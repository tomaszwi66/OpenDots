"""OpenDots Community for Windows. Author: Tomasz Wietrzykowski."""
import ctypes
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import time
import urllib.request

BASE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "OpenDotsCommunity"
PANEL = "http://127.0.0.1:8787"
OLLAMA = "http://127.0.0.1:11434"
CONFIG = DATA / "settings.json"
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def settings():
    if CONFIG.exists():
        return json.loads(CONFIG.read_text("utf-8-sig"))
    return {"language": "auto", "model": os.getenv("DOT_MODEL", "opendots-qwen4:32k")}


def language():
    value = settings()["language"]
    if value in ("en", "pl"):
        return value
    return "pl" if sys.platform == "win32" and ctypes.windll.kernel32.GetUserDefaultUILanguage() & 1023 == 21 else "en"


def get(url):
    try:
        with HTTP.open(url, timeout=2) as response:
            return json.load(response)
    except (OSError, ValueError):
        return None


def spawn(args, name):
    with (DATA / (name + ".log")).open("wb") as log:
        return subprocess.Popen(args, cwd=DATA, stdin=subprocess.DEVNULL,
                                stdout=log, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW)


def serve():
    os.chdir(DATA)
    images = settings().get("creative", False)
    if images:
        import creative
        creative.configure()
    key = DATA / ".webui_secret_key"
    if not key.exists():
        key.write_text(secrets.token_hex(32))
    os.environ.update(FROM_INIT_PY="true", DATA_DIR=str(DATA / "data"),
                      STATIC_DIR=str(DATA / "static"), WEBUI_SECRET_KEY=key.read_text(),
                      CORS_ALLOW_ORIGIN=PANEL, OLLAMA_BASE_URL=OLLAMA,
                      ENABLE_OPENAI_API="false", DEFAULT_MODELS=settings()["model"],
                      ENABLE_WEB_SEARCH="true", WEB_SEARCH_ENGINE="duckduckgo",
                      ENABLE_MEMORIES="true", DO_NOT_TRACK="true",
                      BYPASS_WEB_SEARCH_EMBEDDING_AND_RETRIEVAL="true")
    import open_webui.main as web
    import uvicorn
    from starlette.responses import FileResponse, HTMLResponse, Response
    from fastapi import APIRouter, Depends

    original = web.SPAStaticFiles.get_response
    index = (Path(web.FRONTEND_BUILD_DIR) / "index.html").read_text("utf8")
    index = index.replace("</body>", '<script defer src="/dot.js"></script></body>')

    async def page(self, path, scope):
        name = path.lstrip("/")
        headers = {"Cache-Control": "no-store"}
        if name == "dot.js":
            prefs = json.dumps({"language": language(), "model": settings()["model"], "creative": images})
            return Response("window.dotPrefs=" + prefs + ";\n" + (BASE / name).read_text("utf8"),
                            media_type="application/javascript", headers=headers)
        if name in {"Dot.png", "lab.html", "lab.js", "worker.js"}:
            if name == "worker.js":
                headers["Content-Security-Policy"] = (
                    "default-src 'none'; script-src 'self' 'unsafe-eval' 'wasm-unsafe-eval'; "
                    "connect-src " + PANEL + "/pyodide/")
            return FileResponse(BASE / name, headers=headers)
        response = await original(self, path, scope)
        if str(getattr(response, "path", "")).endswith("index.html"):
            return HTMLResponse(index, headers=headers)
        return response

    web.SPAStaticFiles.get_response = page
    router = APIRouter()
    if images:
        creative.routes(router, web.get_admin_user, settings()["model"])

    @router.post("/dot/gpu")
    def gpu(free: bool = False, user=Depends(web.get_admin_user)):
        def active():
            return (get(OLLAMA + "/api/ps") or {}).get("models", [])
        model = settings()["model"]
        if free and any(m["name"] == model for m in active()):
            data = json.dumps({"model": model, "keep_alive": 0}).encode()
            request = urllib.request.Request(OLLAMA + "/api/generate", data,
                                             {"Content-Type": "application/json"})
            with HTTP.open(request, timeout=30) as reply:
                reply.read()
        return {"models": active(), "devices": [], "errors": []}

    web.app.router.routes[0:0] = router.routes
    uvicorn.run(web.app, host="127.0.0.1", port=8787, loop="none")


def launch():
    import tkinter as tk
    from tkinter import messagebox
    pl = language() == "pl"
    root = tk.Tk()
    root.title("OpenDots")
    root.iconbitmap(str(BASE / "Dot.ico"))
    root.configure(bg="#101819")
    width, height = root.winfo_screenwidth(), root.winfo_screenheight()
    root.geometry(f"380x260+{(width-380)//2}+{(height-260)//2}")
    picture = tk.PhotoImage(file=str(BASE / "Dot.png")).subsample(9)
    tk.Label(root, image=picture, bg="#101819").pack(pady=18)
    label = tk.Label(root, fg="#89ffe1", bg="#101819", font=("Segoe UI", 13))
    label.pack()

    def wait(url, caption, process):
        label.config(text=caption)
        for _ in range(600):
            root.update()
            result = get(url)
            if result is not None:
                return result
            if process.poll() is not None:
                break
            time.sleep(.5)
        raise RuntimeError(caption + "\n" + str(DATA))

    try:
        root.update()
        os.environ["OLLAMA_HOST"] = "127.0.0.1:11434"
        tags = get(OLLAMA + "/api/tags")
        if tags is None:
            exe = shutil.which("ollama") or str(DATA.parent / "Programs/Ollama/ollama.exe")
            tags = wait(OLLAMA + "/api/tags", "Ollama", spawn([exe, "serve"], "ollama"))
        model = settings()["model"]
        if not any(item["name"] == model for item in tags["models"]):
            raise RuntimeError(("Brak modelu: " if pl else "Missing model: ") + model)
        if not get(PANEL + "/api/version"):
            if settings().get("creative"):
                import creative
                creative.start(get, spawn)
            process = spawn([Path(sys.executable).with_name("python.exe"), BASE / "opendots.py", "--serve"], "web")
            wait(PANEL + "/api/version", "Uruchamiam Dot..." if pl else "Starting Dot...", process)
        with HTTP.open(PANEL + "/dot.js", timeout=5) as response:
            if not response.read(64).startswith(b"window.dotPrefs="):
                raise RuntimeError("Port 8787")
        edge = next(Path(os.environ[k]) / "Microsoft/Edge/Application/msedge.exe"
                    for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")
                    if k in os.environ and (Path(os.environ[k]) / "Microsoft/Edge/Application/msedge.exe").exists())
        w, h = min(1240, width-32), min(880, height-88)
        from urllib.parse import urlencode
        url = PANEL + "/?" + urlencode({"models": model})
        spawn([edge, "--app=" + url, f"--window-size={w},{h}",
               f"--window-position={(width-w)//2},{(height-h)//2}"], "edge")
    except Exception as error:
        messagebox.showerror("OpenDots", str(error))
    finally:
        root.destroy()


if __name__ == "__main__":
    DATA.mkdir(parents=True, exist_ok=True)
    if "--setup" in sys.argv:
        prefs = settings()
        if "DOT_CREATIVE" in os.environ:
            prefs["creative"] = os.environ["DOT_CREATIVE"] == "1"
        if os.getenv("DOT_MODEL"):
            prefs["model"] = os.environ["DOT_MODEL"]
        tmp = CONFIG.with_suffix(".tmp")
        tmp.write_text(json.dumps(prefs, indent=2), "utf8")
        tmp.replace(CONFIG)
    elif "--serve" in sys.argv:
        serve()
    else:
        launch()

