#!/usr/bin/env bash

if (( $# == 0 )); then
    echo "Usage: $0 PID [PID ...]" >&2
    exit 2
fi

declare -A targets
for pid in "$@"; do
    if [[ ! $pid =~ ^[1-9][0-9]*$ || $pid == 1 || $pid == "$$" || $pid == "$PPID" ]]; then
        echo "Invalid PID: $pid" >&2
        exit 2
    fi
    if [[ ! -d /proc/$pid ]]; then
        echo "Process $pid was not found" >&2
        exit 2
    fi
    if [[ ! -O /proc/$pid ]]; then
        echo "Process $pid belongs to another user" >&2
        exit 2
    fi
    targets[$pid]=1
done

result=0
for pid in "${!targets[@]}"; do
    if [[ -d /proc/$pid ]] && ! kill -TERM "$pid"; then
        result=1
    fi
done

for (( attempt=0; attempt<30; attempt++ )); do
    pending=0
    for pid in "${!targets[@]}"; do
        if [[ -d /proc/$pid ]]; then
            pending=1
            break
        fi
    done
    (( pending )) || break
    sleep 0.1
done

for pid in "${!targets[@]}"; do
    if [[ -d /proc/$pid ]]; then
        echo "Process $pid is still present after SIGTERM" >&2
        result=1
    else
        echo "Process $pid is absent"
    fi
done
exit "$result"
