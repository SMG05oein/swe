"""Modal serverless GPU hosting for the cheonan-safety Ollama model."""

import os
import subprocess
import time
import urllib.request
import modal

APP_NAME = "cheonan-safety-ollama"
VOLUME_NAME = "cheonan-safety-models"
MOUNT_DIR = "/root/models"
OLLAMA_MODELS_DIR = f"{MOUNT_DIR}/ollama"
AI_FILES_DIR = f"{MOUNT_DIR}/ai_files"
MODEL_NAME = "cheonan-safety"

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("curl", "ca-certificates", "zstd")
    .run_commands("curl -fsSL https://ollama.com/install.sh | sh")
)

app = modal.App(APP_NAME)
volume = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)


def _wait_for_ollama(timeout_sec: int = 60) -> None:
    """Poll local Ollama HTTP server until it accepts requests."""
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        try:
            with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=2) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(1)
    raise RuntimeError("Ollama server did not become ready in time.")


def _ensure_model_registered(env: dict[str, str]) -> None:
    """Register cheonan-safety from Modelfile into the persistent volume once."""
    listed = subprocess.run(
        ["ollama", "list"],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    if MODEL_NAME in listed.stdout:
        return

    modelfile = os.path.join(AI_FILES_DIR, "Modelfile")
    gguf = os.path.join(AI_FILES_DIR, "Qwen2.5-7B-Instruct.Q4_K_M.gguf")
    if not (os.path.exists(modelfile) and os.path.exists(gguf)):
        raise FileNotFoundError(
            f"Missing model assets in {AI_FILES_DIR}. "
            "Upload Modelfile and Qwen2.5-7B-Instruct.Q4_K_M.gguf to the Modal Volume first."
        )

    subprocess.run(
        ["ollama", "create", MODEL_NAME, "-f", "Modelfile"],
        cwd=AI_FILES_DIR,
        env=env,
        check=True,
    )
    volume.commit()


@app.cls(
    image=image,
    gpu="T4",
    volumes={MOUNT_DIR: volume},
    scaledown_window=300,
    timeout=600,
)
class OllamaServer:
    """Serverless T4 GPU container serving Ollama on port 11434."""

    @modal.web_server(11434, startup_timeout=180)
    def serve(self) -> None:
        os.makedirs(OLLAMA_MODELS_DIR, exist_ok=True)
        env = os.environ.copy()
        env["OLLAMA_HOST"] = "0.0.0.0:11434"
        env["OLLAMA_MODELS"] = OLLAMA_MODELS_DIR
        env["OLLAMA_KEEP_ALIVE"] = "5m"

        subprocess.Popen(["ollama", "serve"], env=env)
        _wait_for_ollama(timeout_sec=60)
        _ensure_model_registered(env)
