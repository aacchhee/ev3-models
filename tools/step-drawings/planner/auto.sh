#!/bin/bash
export ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT" || exit 1
[[ "$1" =~ ^[a-z0-9-]+$ ]] || exit 2
# auto.sh MODEL COLS SIZE: write the plan, choose the views, draw all steps, lay them out in $ROOT/build/v-MODEL.png
M=$1; cd $ROOT/tools/step-drawings/planner; python3 p_${M//-/_}.py || exit 1
cd $ROOT/cad/lessons/geometry/models
python3 -B buildsteps.py $M --draw $ROOT/build/lib-1 --views || exit 1
N=$(python3 -c "import json;print(len(json.load(open('$M/plan.json'))['steps']))")
rm -f $M/steps/*.png; bash $ROOT/tools/step-drawings/planner/draw.sh $M $N
python3 $ROOT/tools/step-drawings/checks/csheet.py $ROOT/build/v-$M.png $2 $3 $M/steps/*.png
