#!/bin/bash
# runner.sh: runs the families of queue.txt, one line at a time from the top, each as queue.sh does. Only one runs at a time, so this session has one request on the GPU lock.
# A family is added by a line at the end of queue.txt: '<family> [lines]'.
cd "$(dirname "$0")"
# one runner at a time, by a lock of this folder: a process of another session whose command holds the words queue.sh must not keep this one waiting
exec 9> runner.lock
flock 9
while item=$(head -n 1 queue.txt 2>/dev/null) && [ -n "$item" ]; do
    sed -i 1d queue.txt
    ./queue.sh "$item"
done
echo queue-finished >> proof-queue.log
