#!/bin/bash
export ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT" || exit 1
[[ "$1" =~ ^[a-z0-9-]+$ ]] || exit 2
# ways.sh : print the steps of all six guides whose parts cannot be drawn on a possible way (collars, blocked pins)
cd $ROOT/cad/lessons/geometry/models
printf '%s\n' ${@:-nxtbot cyberbot four-wheel-sumo compact-bot endeavour nxt-camp-bot} | xargs -P 4 -I{} sh -c 'python3 -B buildsteps.py {} --draw $ROOT/build/lib-1 --check > $ROOT/build/c-{} 2>&1; cat $ROOT/build/c-{}'
