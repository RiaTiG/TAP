#!/bin/bash
set -eu
cd "$(dirname "$0")"
if [ "$(id -u)" -ne 0 ]; then
    echo "Запустите: sudo bash setup-host.sh" >&2
    exit 1
fi

docker compose create
python3 - <<'PY'
import re
import shutil
from pathlib import Path

config = Path('/etc/postgresql/17/main/postgresql.conf')
hba = Path('/etc/postgresql/17/main/pg_hba.conf')
for path in (config, hba):
    backup = Path(str(path) + '.tap-lr5.bak')
    if not backup.exists():
        shutil.copy2(path, backup)

text = config.read_text()
setting = "listen_addresses = 'localhost,10.20.11.1'"
if re.search(r'^\s*listen_addresses\s*=', text, re.MULTILINE):
    text = re.sub(r'^\s*listen_addresses\s*=.*$', setting, text, flags=re.MULTILINE)
else:
    text += '\n' + setting + '\n'
config.write_text(text)
rule = 'host equipment equipment_user 10.20.11.0/24 scram-sha-256'
text = hba.read_text()
if rule not in text.splitlines():
    hba.write_text('# TAP LR5\n' + rule + '\n' + text)
PY

install -d /etc/systemd/system/postgresql@17-main.service.d
printf '[Unit]\nAfter=docker.service\n' > /etc/systemd/system/postgresql@17-main.service.d/tap-lr5.conf
systemctl daemon-reload
systemctl restart postgresql@17-main
pg_isready -h 127.0.0.1 -p 5432
pg_isready -h 10.20.11.1 -p 5432
