#!/bin/bash
export ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT" || exit 1
[[ "$1" =~ ^[a-z0-9-]+$ ]] || exit 2
# draw.sh MODEL N [ranges... | stale]: draw all N steps, the given ones, or those that changed since they were drawn, on four cores
M=$1; N=$2; shift 2
cd $ROOT/cad/lessons/geometry/models
rm -f $ROOT/build/draw-$M-*.txt
[ "$1" = stale ] && { set -- $(python3 $ROOT/tools/step-drawings/checks/stale.py $M); [ $# -eq 0 ] && { echo nothing to draw; exit; }; echo drawing $*; }
if [ $# -gt 0 ]; then L="$@"; else L=$(for ((i=1;i<=N;i+=5)); do e=$((i+4)); [ $e -gt $N ] && e=$N; echo $i-$e; done); fi
echo $L | tr ' ' '\n' | xargs -P 4 --process-slot-var=S -I{} sh -c 'python3 -B buildsteps.py '$M' --draw $ROOT/build/lib-$((S+1)) --only {} > $ROOT/build/draw-'$M'-{}.txt 2>&1 || echo FAILED {}'
cat $ROOT/build/draw-$M-*.txt | grep "FAILED\|hides\|barely\|end-on\|without room\|Error\|cannot\|no known\|collar" | sort -u
python3 $ROOT/tools/step-drawings/checks/stale.py $M --mark $L
