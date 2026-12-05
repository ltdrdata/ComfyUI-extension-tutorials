#!/bin/bash
# Fetches one row of civitai-characters.tsv into ComfyUI/models/loras/characters/<family>: the key of the environment (CIVITAI_API_KEY) goes to civitai.com only; checks the sha256 Civitai lists, then moves the file in place.
#   fetch_civitai.sh "<row>"
IFS=$'\t' read -r family base version name file kb sha words <<< "$1"
out="/mnt/teratera/git/ComfyUI/models/loras/characters/$family/$file"
[ -f "$out" ] && { echo "have  characters/$family/$file"; exit 0; }
mkdir -p "$(dirname "$out")"
[ -n "$CIVITAI_API_KEY" ] || { echo "no CIVITAI_API_KEY in the environment"; exit 1; }
# the key goes to civitai.com only: curl does not pass a bearer on to the host a redirect names
code=$(curl -sS -L -A "lora-structure-survey/1.0" --oauth2-bearer "$CIVITAI_API_KEY" -C - --retry 3 --retry-delay 10 -o "$out.part" -w "%{http_code}" "https://civitai.com/api/download/models/$version")
[ "$code" = 200 ] || [ "$code" = 206 ] || { echo "HTTP$code characters/$family/$file (version $version)"; rm -f "$out.part"; exit 1; }
[ "$(sha256sum "$out.part" | cut -d' ' -f1)" = "$sha" ] || { echo "SHA   characters/$family/$file"; exit 1; }
mv "$out.part" "$out" && echo "ok    characters/$family/$file $(date +%H:%M:%S)"
