from pathlib import Path
import os
import secrets
import stat
import sys


def prepare(path):
    path = Path(path)
    if path.exists():
        values = dict(line.split("=", 1) for line in path.read_text().splitlines() if "=" in line)
        required = ("DJANGO_SECRET_KEY", "POSTGRES_PASSWORD", "POSTGRES_DB", "POSTGRES_USER", "POSTGRES_HOST")
        if not all(values.get(key) for key in required):
            raise RuntimeError("Неполный файл окружения ЛР7")
        if values["POSTGRES_DB"] != "pinsky_equipment_lab7" or values["POSTGRES_HOST"] != "db":
            raise RuntimeError("Ожидается отдельная база ЛР7")
        if stat.S_IMODE(path.stat().st_mode) != 0o600:
            raise RuntimeError("Для файла окружения нужны права 600")
        return path
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    values = {
        "DJANGO_SECRET_KEY": secrets.token_urlsafe(48),
        "DJANGO_DEBUG": "1",
        "DJANGO_ALLOWED_HOSTS": os.environ.get("LAB7_ALLOWED_HOSTS", "localhost,127.0.0.1"),
        "POSTGRES_DB": "pinsky_equipment_lab7",
        "POSTGRES_USER": "pinsky_lab7",
        "POSTGRES_PASSWORD": secrets.token_urlsafe(32),
        "POSTGRES_HOST": "db",
        "POSTGRES_PORT": "5432",
    }
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w") as stream:
        stream.write("".join(f"{key}={value}\n" for key, value in values.items()))
    return path


if __name__ == "__main__":
    prepare(sys.argv[1])
    print("Окружение ЛР7 подготовлено")
