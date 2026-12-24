#!/bin/sh
# De hele eindrender van de grote tuin, hervatbaar: wat er al staat wordt overgeslagen.  sh blender/alles.sh
# Volgorde: beplantingsplan, grove rit, dieptekaarten, groei en seizoenen, fijne rit.
cd "$(dirname "$0")/.." || exit 1; R=blender/renders; M=moment-tuin; mkdir -p $R/$M; T=blender/assets/tafel/maquette.json
if [ ! -f $R/plan-klaar ]; then sh blender/draai.sh e-plan.txt halte 64 1 goud maquette=$T beeld=32 naam=plan-los >/dev/null && node gereedschap-tafel.mjs && touch $R/plan-klaar || exit 1; fi
rit() { sh blender/draai.sh "e-rit-$1.txt" rit 1600 56 goud rit-tuin "$1" >/dev/null; }
moment() { [ -f "$R/$M/$1.png" ] && return; n=$1; shift; sh blender/draai.sh "e-$n.txt" halte 1600 72 "$@" "naam=$M/bezig-$n" >/dev/null && mv "$R/$M/bezig-$n.png" "$R/$M/$n.png"; }
rit 8
sh blender/draai.sh e-diepte.txt diep 480 1 goud diepte-tuin >/dev/null
moment groei-3 goud beeld=32 groei=1
moment groei-0 goud beeld=32 groei=0
moment groei-1 goud beeld=32 groei=0.33
moment groei-2 goud beeld=32 groei=0.66
moment seizoen-1 goud beeld=104 seizoen=zomer
moment seizoen-0 goud beeld=104 seizoen=lente
moment seizoen-2 goud beeld=104 seizoen=herfst
moment seizoen-3 winter beeld=104 seizoen=winter
rit 2
rit 1
for d in rit-tuin diepte-tuin $M; do echo "$d $(ls $R/$d | grep -c '^[a-z0-9-]*\.png$')"; done
grep -a "Error" $R/e-*.txt || true
