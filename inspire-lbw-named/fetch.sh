#!/bin/bash
# Fetches one row of manifest.tsv into ComfyUI/models: resumes, checks the sha256 the hub gives, then moves the file in place.
#   fetch.sh "<row>"      (no token is sent)
MODELS=/mnt/teratera/git/ComfyUI/models
IFS=$'\t' read -r family kind repo path dest size sha <<< "$1"
out="$MODELS/$dest"
[ -f "$out" ] && [ "$(stat -c %s "$out")" = "$size" ] && { echo "have  $dest"; exit 0; }
mkdir -p "$(dirname "$out")"
url="https://huggingface.co/$repo/resolve/main/$(python3 -I -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$path")"
for try in 1 2 3 4 5; do
    env -u HF_TOKEN -u HUGGING_FACE_HUB_TOKEN curl -sS -L --fail -C - --retry 5 --retry-delay 10 -o "$out.part" "$url" && break
    sleep 20
done
got=$(stat -c %s "$out.part" 2>/dev/null)
[ "$got" = "$size" ] || { echo "SIZE  $dest got=$got want=$size"; exit 1; }
[ -z "$sha" ] || [ "$(sha256sum "$out.part" | cut -d' ' -f1)" = "$sha" ] || { echo "SHA   $dest"; exit 1; }
mv "$out.part" "$out" && echo "ok    $dest $(date +%H:%M:%S)"
