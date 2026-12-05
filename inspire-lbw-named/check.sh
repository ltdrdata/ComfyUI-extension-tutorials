#!/bin/bash
# check.sh <a copy of pictures.py>: builds the graph of every family from the copy, without a server, and says which do not build. Run before the copy replaces pictures.py.
copy=$(readlink -f "$1"); here=$(dirname "$(readlink -f "$0")"); work=$(mktemp -d)
cp "$copy" $work/pictures.py && cp $here/catalog.py $here/sound_compare.py $here/plan.json $work/ && cd $work && fails=0
for family in $(python3 -c "import json;print(' '.join(k for k,v in json.load(open('plan.json')).items() if 'cannot' not in v))"); do
    mkdir -p pictures/$family && echo '{}' > pictures/$family/record.json
    python pictures.py describe pictures $family > /dev/null 2> err.txt || { fails=$((fails + 1)); echo "does not build: $family: $(tail -1 err.txt)"; }
done
rm -rf $work; echo "families that do not build: $fails"; [ $fails = 0 ]
