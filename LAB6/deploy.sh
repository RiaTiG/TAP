#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [ "$(id -u)" -ne 0 ]; then
    echo "Запустите: sudo bash deploy.sh" >&2
    exit 1
fi

k3s kubectl wait --for=create node/pinsky-node --timeout=180s
k3s kubectl wait --for=condition=Ready node/pinsky-node --timeout=180s
k3s kubectl -n kube-system rollout status deployment/coredns --timeout=300s
k3s kubectl apply -f namespace.yml
python3 - <<'PY'
import base64
import json
import pathlib
import subprocess

existing = subprocess.run(
    ['k3s', 'kubectl', '-n', 'pinsky-lab6', 'get', 'secret',
     'pinsky-private', '--ignore-not-found', '-o', 'json'],
    check=True, capture_output=True, text=True,
)
if existing.stdout.strip():
    data = json.loads(existing.stdout).get('data', {})
    assert all(data.get(key) for key in ('DJANGO_SECRET_KEY', 'POSTGRES_PASSWORD'))
    print('Secret ЛР6 сохранён без изменения реквизитов')
else:
    lab5 = pathlib.Path.cwd().parent / 'LAB5'
    result = subprocess.run(
        ['docker', 'compose', '-f', str(lab5 / 'docker-compose.yaml'),
         'config', '--format', 'json'], cwd=lab5,
        check=True, capture_output=True, text=True,
    )
    environment = json.loads(result.stdout)['services']['web']['environment']
    keys = ('DJANGO_SECRET_KEY', 'POSTGRES_PASSWORD')
    assert all(environment.get(key) for key in keys), 'Заполните приватный LAB5/.env'
    secret = {
        'apiVersion': 'v1', 'kind': 'Secret',
        'metadata': {'name': 'pinsky-private', 'namespace': 'pinsky-lab6'},
        'type': 'Opaque',
        'data': {key: base64.b64encode(environment[key].encode()).decode() for key in keys},
    }
    result = subprocess.run(
        ['k3s', 'kubectl', 'apply', '--server-side',
         '--field-manager=pinsky-lab6', '-f', '-'],
        input=json.dumps(secret), check=True, capture_output=True, text=True,
    )
    print(result.stdout.strip())
PY

install -d -m 755 /opt/pinsky-lab6/database /opt/pinsky-lab6/web
k3s kubectl apply -f pv.yml -f pvc.yml -f configmap.yml -f service.yml -f postgresql.yml
k3s kubectl -n pinsky-lab6 rollout status deployment/pinsky-db --timeout=900s
python3 - <<'PY'
import os
import pathlib
import subprocess

private = pathlib.Path('/var/lib/pinsky-lab6-private')
private.mkdir(mode=0o700, parents=True, exist_ok=True)
os.chmod(private, 0o700)
command = [
    'k3s', 'kubectl', '-n', 'pinsky-lab6', 'exec',
    'deployment/pinsky-db', '-c', 'pinsky-db', '--',
]
query = command + ['psql', '-U', 'equipment_user', '-d', 'equipment', '-Atc']
ready = subprocess.check_output(
    query + ["SELECT to_regclass('public.django_migrations') IS NOT NULL"], text=True,
).strip()
if ready != 't':
    snapshot = private / 'initial.dump'
    if not snapshot.exists():
        import tempfile
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                mode='wb', dir=private, prefix='initial-', suffix='.dump.tmp', delete=False,
            ) as stream:
                temporary = pathlib.Path(stream.name)
                subprocess.run(
                    ['runuser', '-u', 'postgres', '--', 'pg_dump', '-Fc',
                     '-d', 'equipment'], stdout=stream, check=True,
                )
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, snapshot)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    with snapshot.open('rb') as stream:
        subprocess.run(
            ['k3s', 'kubectl', '-n', 'pinsky-lab6', 'exec', '-i',
             'deployment/pinsky-db', '-c', 'pinsky-db', '--',
             'pg_restore', '-U', 'equipment_user', '-d', 'equipment',
             '--no-owner', '--no-acl', '--single-transaction', '--exit-on-error'],
            stdin=stream, check=True,
        )
count = subprocess.check_output(query + ['SELECT count(*) FROM inventory_equipment'], text=True).strip()
print('Записей оборудования в базе ЛР6: ' + count)
PY

k3s kubectl apply -f deployment.yml
k3s kubectl -n pinsky-lab6 rollout status deployment/pinsky-web --timeout=900s
k3s kubectl -n pinsky-lab6 get pods,svc,pvc
