from pathlib import Path
import fcntl
import os
import shutil
import subprocess
import tempfile

from prepare_env import prepare

BASE = Path(__file__).resolve().parent
PRIVATE = Path.home() / ".config/pinsky-lab7"
PRIVATE.mkdir(parents=True, exist_ok=True, mode=0o700)
addresses = subprocess.check_output(["hostname", "-I"], text=True).split()
os.environ["LAB7_ALLOWED_HOSTS"] = ",".join(["localhost", "127.0.0.1", *addresses])
environment = prepare(PRIVATE / "runtime.env")
image = "riatig/tap-equipment:lab5@sha256:dd9e203a0f22e0ddb49c1dc6e50b6b10b30d9d60dd8f886c980ee66c13b80252"

with (PRIVATE / "local.lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    with tempfile.TemporaryDirectory(prefix="pinsky-lab7-") as temporary:
        staging = Path(temporary)
        subprocess.run([
            "git", "clone", "--quiet", "--no-checkout", "--depth", "1",
            "https://github.com/RiaTiG/TAP.git", str(staging),
        ], check=True)
        source = staging / "LAB7"
        source.mkdir()
        for name in ("Dockerfile", ".dockerignore", "compose.yaml", "prepare_env.py", "pipeline.sh", "check_app.py"):
            shutil.copyfile(BASE / name, source / name)
        for name in ("inventory", "templates", "static"):
            shutil.copytree(BASE / name, source / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        workflow = staging / ".github/workflows/lab7.yml"
        workflow.parent.mkdir(parents=True)
        shutil.copyfile(BASE.parent / ".github/workflows/lab7.yml", workflow)
        mounts = " ".join((
            "--volume /usr/bin/docker:/usr/bin/docker:ro",
            "--volume /usr/libexec/docker/cli-plugins:/usr/libexec/docker/cli-plugins:ro",
            f"--volume {environment}:/run/secrets/pinsky-lab7.env:ro",
        ))
        command = [
            "act", "workflow_dispatch", "-W", str(workflow),
            "-P", f"ubuntu-24.04={image}", "--pull=false", "--bind",
            "--network", "bridge", "--concurrent-jobs", "1",
            "--env-file", "/dev/null", "--secret-file", "/dev/null", "--var-file", "/dev/null",
            "--env", "LAB7_LOCAL_DEPLOY=1",
            "--env", "LAB7_ENV_FILE=/run/secrets/pinsky-lab7.env",
            "--env", "LAB7_BIND_ADDRESS=0.0.0.0",
            "--container-options", mounts,
        ]
        print("Локальный запуск workflow LAB7 через act", flush=True)
        raise SystemExit(subprocess.run(command, cwd=staging).returncode)
