#!/bin/sh
# De hele eindrender, hervatbaar: wat er al staat wordt overgeslagen.  sh blender/alles.sh
cd "$(dirname "$0")/.." || exit 1; R=blender/renders; mkdir -p $R/moment
moment() { [ -f "$R/moment/$1.png" ] && return; n=$1; shift; sh blender/draai.sh "e-$n.txt" halte 1600 72 "$@" "naam=moment/bezig-$n" >/dev/null && mv "$R/moment/bezig-$n.png" "$R/moment/$n.png"; }
moment seizoen-1 goud beeld=104 seizoen=zomer
moment groei-3 goud beeld=32 groei=1
moment groei-0 goud beeld=32 groei=0
moment groei-1 goud beeld=32 groei=0.33
moment groei-2 goud beeld=32 groei=0.66
moment seizoen-0 goud beeld=104 seizoen=lente
moment seizoen-2 goud beeld=104 seizoen=herfst
moment seizoen-3 winter beeld=104 seizoen=winter
sh blender/draai.sh e-rit.txt rit 1600 56 goud rit 1
