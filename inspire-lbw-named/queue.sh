#!/bin/bash
# queue.sh '<family> [lines][@file under models,file,...]' ...: each family in turn under the GPU lock, once the files it waits for are there.
# A family that fails leaves pictures/<family>/failed.txt, which the catalog shows.
L=/mnt/teratera/git/impact-pack-verify-work/feasibility-2026-12-04/gpu.lock
M=/mnt/teratera/git/ComfyUI/models
cd "$(dirname "$0")"
for item in "$@"; do
    arg=${item%%@*}; family=${arg%% *}
    if [ "$item" != "$arg" ]; then
        for file in $(echo "${item#*@}" | tr ',' ' '); do until [ -f "$M/$file" ]; do sleep 30; done; done
    fi
    # another session's run on the lock, waiting or running, goes first
    while pgrep -af "flock .*gpu.lock" | grep -v "proof.sh" | grep -q .; do sleep 15; done
    mkdir -p pictures/$family && rm -f pictures/$family/failed.txt
    echo "== $family $(date +%T)" >> proof-queue.log
    if ! flock -w 30000 $L env LIMIT=${LIMIT:-900} ./proof.sh "$arg" > logs/$family.log 2>&1; then
        grep -E "exception_message|Error|assert|Killed" logs/$family.log | tail -3 | cut -c1-600 > pictures/$family/failed.txt
        [ -s pictures/$family/failed.txt ] || echo "stopped after ${LIMIT:-900} seconds" > pictures/$family/failed.txt
        python catalog.py
    fi
    cat logs/$family.log >> proof-queue.log
    echo "== end $family $(date +%T)" >> proof-queue.log
done
