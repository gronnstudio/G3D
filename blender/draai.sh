#!/bin/sh
# Blender op de achtergrond met lagere voorrang, zodat de laptop bruikbaar blijft. sh blender/draai.sh <logbestand> <argumenten van wereld.py>
cd "$(dirname "$0")/.." || exit 1; log=$1; shift; mkdir -p blender/renders
nice -n 10 "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -t ${DRADEN:-14} -P blender/wereld.py -- "$@" > "blender/renders/$log" 2>&1
grep -a "^\[\|BOTS\|Error" "blender/renders/$log" | tail -${STAART:-70}
