#!/bin/bash
export ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT" || exit 1
[[ "$1" =~ ^[a-z0-9-]+$ ]] || exit 2
# redo.sh MODEL COLS SIZE: like auto.sh, but keeps the views that are known and lists the drawings that changed in $ROOT/build/v-MODEL.png
M=$1; cd $ROOT/tools/step-drawings/planner; python3 p_${M//-/_}.py || exit 1
cd $ROOT/cad/lessons/geometry/models
rm -rf $ROOT/build/was-$M; cp -r $M/steps $ROOT/build/was-$M
python3 -B buildsteps.py $M --draw $ROOT/build/lib-1 --views --keep || exit 1
python3 -B buildsteps.py $M --draw $ROOT/build/lib-1 --look | tail -n +2 || exit 1
bash $ROOT/tools/step-drawings/planner/draw.sh $M 0 stale
F=$(for f in $M/steps/*.png; do cmp -s $f $ROOT/build/was-$M/$(basename $f) || echo $f; done)
echo changed: $(echo $F | tr ' ' '\n' | grep -o '[0-9]*\.png' | tr -d '\n' | sed 's/\.png/ /g')
[ -n "$F" ] && python3 $ROOT/tools/step-drawings/checks/csheet.py $ROOT/build/v-$M.png $2 $3 $F
