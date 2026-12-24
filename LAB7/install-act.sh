#!/bin/bash
set -euo pipefail
if [ "$(id -u)" -ne 0 ]; then
    echo 'Запустите: sudo bash install-act.sh' >&2
    exit 1
fi
install -d -m 755 /var/cache/pinsky-lab7
cd /var/cache/pinsky-lab7
curl --fail --location --retry 3 'https://github.com/nektos/act/releases/download/v0.2.99/act_Linux_x86_64.tar.gz' -o act.tar.gz
printf '%s  %s\n' '244abf6b011257ae959be907d618a8243863991020190c9107e151b545e32cdd' act.tar.gz | sha256sum --check
tar -xzf act.tar.gz act
install -m 755 act /usr/local/bin/act
act --version
