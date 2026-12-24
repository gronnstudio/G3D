#!/bin/sh
# De hele eindrender, hervatbaar: wat er al staat wordt overgeslagen.  sh blender/alles.sh
# De rit komt in rit-oever: beelden die al in rit staan krijgen alleen een nieuwe uitsnede met de waterplanten, de rest wordt heel gerenderd.
cd "$(dirname "$0")/.." || exit 1; R=blender/renders; M=moment-oever; mkdir -p $R/$M
moment() { [ -f "$R/$M/$1.png" ] && return; n=$1; shift; sh blender/draai.sh "e-$n.txt" halte 1600 72 "$@" "naam=$M/bezig-$n" >/dev/null && mv "$R/$M/bezig-$n.png" "$R/$M/$n.png"; }
sh blender/draai.sh e-rit.txt lap 1600 56 goud rit rit-oever botsing "beelden=$(seq -s, 0 2 240 | sed 's/^/188,176,196,140,216,/')"
moment groei-3 goud beeld=32 groei=1
moment groei-0 goud beeld=32 groei=0
moment groei-1 goud beeld=32 groei=0.33
moment groei-2 goud beeld=32 groei=0.66
moment seizoen-1 goud beeld=104 seizoen=zomer
moment seizoen-0 goud beeld=104 seizoen=lente
moment seizoen-2 goud beeld=104 seizoen=herfst
moment seizoen-3 winter beeld=104 seizoen=winter
sh blender/draai.sh e-rit2.txt lap 1600 56 goud rit rit-oever
