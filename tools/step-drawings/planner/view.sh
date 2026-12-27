#!/bin/bash
export ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT" || exit 1
[[ "$1" =~ ^[a-z0-9-]+$ ]] || exit 2
# view.sh MODEL N COLS SIZE ranges...: write the plan, draw the ranges and lay them out in $ROOT/build/v.png
M=$1; N=$2; C=$3; S=$4; shift 4
python3 $ROOT/tools/step-drawings/planner/p_${M//-/_}.py || exit 1
bash $ROOT/tools/step-drawings/planner/draw.sh $M $N "$@"
F=$(for r in "$@"; do seq -f "$ROOT/cad/lessons/geometry/models/$M/steps/$M-step-%02g.png" ${r%-*} ${r#*-}; done)
python3 $ROOT/tools/step-drawings/checks/csheet.py $ROOT/build/v.png $C $S $F
