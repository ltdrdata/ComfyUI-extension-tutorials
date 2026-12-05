#!/bin/bash
# proof.sh <family or 'family lines'> ...: a GPU server with the named-weights Inspire Pack and ComfyUI-GGUF on port 18203, the pictures of one family, and the server down again. Run under the GPU lock.
S=/mnt/teratera/git/ComfyUI/custom_nodes/comfyui-impact-pack/.claude/skills/verify-impact-pack
W=/mnt/teratera/git/impact-pack-verify-work/lbw-26
export PATH=$HOME/venv/bin:$PATH
# an instance left by a run that was cut off is taken down first
cd $S && { [ ! -f $W/named/gpu/instance.env ] || ./control-impact stop $W/named/gpu > /dev/null 2>&1; }
# FLUX.2 dev: the GGUF loader puts the whole model on the card and leaves no room to sample, so part of the card is kept free and the model is loaded in part
extra=(); case "$1" in flux2dev*) extra=(--server-arg --reserve-vram --server-arg 3);; esac
cd $S && ./control-impact start $W/named/gpu --checkout /mnt/teratera/git/impact-pack-prs3-named-proof --port 18203 --gpu --comfy /mnt/teratera/git/impact-pack-verify-work/comfy-a20552b --with $W/packs/named/comfyui-inspire-pack --with /mnt/teratera/git/ComfyUI/custom_nodes/ComfyUI-GGUF --server-arg --models-directory --server-arg /mnt/teratera/git/ComfyUI/models "${extra[@]}" 2>&1 | tail -1
# FLUX.2 dev takes two minutes and more a picture on this card: its run may last 27 minutes
limit=${LIMIT:-800}; case "$1" in flux2dev*) limit=1620;; esac
cd $W/named && code=0; for family in "$@"; do timeout $limit python pictures.py http://127.0.0.1:18203 pictures $family || code=$?; done
cd $S && ./control-impact stop $W/named/gpu 2>&1 | tail -1 | cut -c1-60
exit $code
