"""Optional local image generation for OpenDots Community."""
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import threading
import time
import urllib.request
import venv
import zipfile

HOME = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "OpenDotsCommunity" / "creative"
COMFY = HOME / "ComfyUI-0.46.0"
PYTHON = HOME / "venv/Scripts/python.exe"
URL = "http://127.0.0.1:8191"
FLOW = Path(__file__).with_name("flux.json")
LOCK = threading.Lock()
ASSETS = [
    ("diffusion_models", "black-forest-labs/FLUX.2-klein-4B", "flux-2-klein-4b.safetensors", 7751105712),
    ("text_encoders", "Comfy-Org/z_image_turbo", "qwen_3_4b.safetensors", 8044982048),
    ("vae", "Comfy-Org/flux2-dev", "flux2-vae.safetensors", 336213556),
]


def download(url, dest, size=None):
    if size and dest.exists() and dest.stat().st_size == size:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(".part")
    subprocess.run(["curl.exe", "-fL", "--retry", "3", "-o", str(part), url], check=True)
    if size and part.stat().st_size != size:
        raise ValueError("Unexpected file size: " + dest.name)
    part.replace(dest)


def install():
    HOME.mkdir(parents=True, exist_ok=True)
    if not (COMFY / "main.py").exists():
        archive = HOME / "comfy.zip"
        download("https://github.com/Comfy-Org/ComfyUI/archive/refs/tags/v0.46.0.zip", archive)
        with zipfile.ZipFile(archive) as z:
            z.extractall(HOME)
    if not PYTHON.exists():
        venv.create(HOME / "venv", with_pip=True)
    pip = [str(PYTHON), "-m", "pip", "install", "--no-cache-dir"]
    subprocess.run(pip + ["torch", "torchvision", "torchaudio", "--index-url",
                          "https://download.pytorch.org/whl/cu130"], check=True)
    subprocess.run(pip + ["-r", str(COMFY / "requirements.txt")], check=True)
    subprocess.run([PYTHON, "-c", "import torch; assert torch.cuda.is_available(), 'CUDA unavailable'"], check=True)
    for folder, repo, name, size in ASSETS:
        sub = "" if folder == "diffusion_models" else "split_files/" + folder + "/"
        download(f"https://huggingface.co/{repo}/resolve/main/{sub}{name}",
                 COMFY / "models" / folder / name, size)


def workflow(text):
    flow = json.loads(FLOW.read_text("utf8"))
    flow["6"]["inputs"]["text"] = text
    flow["12"]["inputs"]["noise_seed"] = secrets.randbits(48)
    return flow


def configure():
    nodes = [{"type": "prompt", "key": "text", "node_ids": ["6"]},
             {"type": "seed", "key": "noise_seed", "node_ids": ["12"]}]
    os.environ.update(ENABLE_IMAGE_GENERATION="true", IMAGE_GENERATION_ENGINE="comfyui",
                      COMFYUI_BASE_URL=URL, IMAGE_SIZE="1024x1024", IMAGE_STEPS="4",
                      IMAGE_GENERATION_MODEL=ASSETS[0][2], COMFYUI_WORKFLOW=FLOW.read_text("utf8"),
                      COMFYUI_WORKFLOW_NODES=json.dumps(nodes))


def start(get, spawn):
    if not get(URL + "/system_stats"):
        spawn([PYTHON, COMFY / "main.py", "--disable-auto-launch", "--listen", "127.0.0.1",
               "--port", "8191", "--lowvram"], "comfy")


def request(url, data=None):
    req = urllib.request.Request(url, None if data is None else json.dumps(data).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=60) as r:
        return json.load(r)


def routes(router, admin, model):
    from fastapi import Depends, HTTPException, Response

    @router.post("/dot/image")
    def image(body: dict, user=Depends(admin)):
        text = str(body.get("prompt", "")).strip()
        if not 0 < len(text) <= 4000:
            raise HTTPException(400, "Prompt: 1-4000 characters")
        if not LOCK.acquire(False):
            raise HTTPException(409, "Image generation in progress")
        try:
            ollama = "http://127.0.0.1:11434/api/"
            if any(m["name"] == model for m in request(ollama + "ps")["models"]):
                request(ollama + "generate", {"model": model, "keep_alive": 0, "stream": False})
            job = request(URL + "/prompt", {"prompt": workflow(text)})["prompt_id"]
            for _ in range(600):
                time.sleep(1)
                result = request(URL + "/history/" + job).get(job)
                if not result:
                    continue
                files = result.get("outputs", {}).get("9", {}).get("images", [])
                if not files:
                    raise HTTPException(502, "ComfyUI failed. Check comfy.log")
                name = files[0]["filename"]
                path = (COMFY / "output" / name).resolve()
                if path.parent != (COMFY / "output").resolve() or not name.startswith("OpenDots_") or path.suffix != ".png":
                    raise HTTPException(502, "Unexpected output")
                return Response(path.read_bytes(), media_type="image/png")
            raise HTTPException(504, "Image timeout")
        except OSError as exc:
            raise HTTPException(503, "Check ComfyUI and comfy.log") from exc
        finally:
            try:
                request(URL + "/free", {"unload_models": True, "free_memory": True})
            except (OSError, ValueError):
                pass
            LOCK.release()


if __name__ == "__main__":
    install()

