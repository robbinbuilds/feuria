#!/bin/bash
# turning-4: espresso actors/props for tp4-scene, tp4-bold, tp4-s1, tp4-s2 (run from anywhere)
cd /Users/matteodecenzo/BBH
PY=feuria_art/.venv/bin/python
E=feuria_art/work/turning-points/turning-4/esp
S="centered, simple flat shapes, earthy colors, plain white background"
F="standing, full body, facing right in three-quarter view, $S"
# at most 2 requests in flight (espresso returns 502 when many run at once)
job() { [ -s "$E/$1.svg" ] && return; while [ "$(jobs -rp | wc -l)" -ge 2 ]; do sleep 2; done
        $PY feuria_art/tools/espresso.py "$E/$1.svg" "$2" & }
job reeve "a heavy-set old man with a trimmed white beard in a long dark red wool coat and a gold chain of office, one hand raised holding a tall pole, $F"
job townsman "a bearded craftsman in a brown leather vest and a dark red shirt with rolled sleeves, $F"
job townswoman "a middle-aged woman in a dark red shawl and a long brown dress, hands clasped, $F"
job smith "a broad forge worker man in a leather apron over a rust red shirt, sleeves rolled up, fists on hips, $F"
job delegate_fr "a woman in a long golden yellow cloak with green trim and the hood up, $F"
job delegate_lw "a delegate man in a long slate blue coat with a cream high collar, a slate blue cap, hands behind his back, $F"
job guard "a town guard in a deep red-brown tabard over grey chainmail and a round steel helmet, both hands pulling down on a rope above his head, $F"
job carpenter "a carpenter man in a plain shirt and leather apron carrying a long wooden plank on his shoulder, walking, $F"
job mason "a young woman builder in a brown work tunic and headscarf holding a wooden mallet, looking up, $F"
job delegate_fr2 "a woman with braided brown hair in a long golden yellow coat with a green sash, holding a rolled paper, $F"
job wagon_gold "a covered wooden wagon with a yellow canvas cover pulled by a small green dragon, side view, single object, $S"
job wagon_blue "a covered wooden cart with a slate blue canvas top pulled by a small green dragon, side view, single object, $S"
# revision: Lowmere delegate without modern cap/tie (tp4-scene + tp4-s2), horse-sized drake for the s1 wagons
job delegate_lw3 "a medieval man in a long slate blue wool robe-coat to the ankles with cream trim on the hem and cuffs, a soft slate blue cloth hood over his head, no hat, hands clasped in front, $F"
job drake "a green-brown four-legged working dragon as big as a draft horse, with a leather harness and collar, walking, side view facing left, full body, single object, $S"
wait
echo ALLDONE
