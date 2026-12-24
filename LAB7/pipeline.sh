#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export COMPOSE_PROJECT_NAME=pinsky-lab7
export LAB7_ENV_FILE="${LAB7_ENV_FILE:-.private/runtime.env}"

if [ "${GITHUB_ACTIONS:-}" != true ] || [ "${ACT:-}" = true ]; then
    if [ "${LAB7_LOCAL_DEPLOY:-}" != 1 ]; then
        echo 'Для локального стенда задайте LAB7_LOCAL_DEPLOY=1' >&2
        exit 1
    fi
fi

dc() { docker compose -f compose.yaml "$@"; }
case "${1:-}" in
    prepare)
        python3 prepare_env.py "$LAB7_ENV_FILE"
        docker compose version
        dc config --quiet
        ;;
    build)
        dc build web
        ;;
    deploy)
        dc up -d --wait --wait-timeout 120 db
        dc run --rm --no-deps web python manage.py migrate --noinput
        dc run --rm --no-deps web python manage.py load_demo
        dc up -d --wait --wait-timeout 120 --no-deps --force-recreate web
        dc ps
        ;;
    check)
        dc exec -T web python - < check_app.py
        ;;
    cleanup)
        if [ -f "$LAB7_ENV_FILE" ]; then dc down; fi
        ;;
    *)
        echo 'Использование: bash pipeline.sh prepare|build|deploy|check|cleanup' >&2
        exit 2
        ;;
esac
