#!/bin/bash
# Fetches one row of civitai-measure.tsv into ComfyUI/models/loras/<folder>, a LoRA for the measurements on real files. Tried without a key first; the key of the
# environment (CIVITAI_API_KEY) is used only if Civitai asks for a login, and goes to civitai.com only. Checks the sha256 Civitai lists, then moves the file in place.
#   fetch_civitai_to.sh "<row>"
IFS=$'\t' read -r folder base version name file kb sha <<< "$1"
out="/mnt/teratera/git/ComfyUI/models/loras/$folder/$file"
[ -f "$out" ] && { echo "have  $folder/$file"; exit 0; }
mkdir -p "$(dirname "$out")"
how=anonymous
code=$(curl -sS -L -A "lora-structure-survey/1.0" --retry 3 --retry-delay 10 -o "$out.part" -w "%{http_code}" "https://civitai.com/api/download/models/$version")
if [ "$code" = 401 ] || [ "$code" = 403 ]; then
    [ -n "$CIVITAI_API_KEY" ] || { echo "HTTP$code and no CIVITAI_API_KEY: $folder/$file"; rm -f "$out.part"; exit 1; }
    how=key
    # curl does not pass a bearer on to the host a redirect names
    code=$(curl -sS -L -A "lora-structure-survey/1.0" --oauth2-bearer "$CIVITAI_API_KEY" --retry 3 --retry-delay 10 -o "$out.part" -w "%{http_code}" "https://civitai.com/api/download/models/$version")
fi
[ "$code" = 200 ] || { echo "HTTP$code $folder/$file (version $version)"; rm -f "$out.part"; exit 1; }
[ "$(sha256sum "$out.part" | cut -d' ' -f1)" = "$sha" ] || { echo "SHA   $folder/$file"; exit 1; }
mv "$out.part" "$out" && echo "ok    $folder/$file ($how) $(date +%H:%M:%S)"
