#!/bin/bash
# fetch.sh: everything the film needs that is not in git, onto the disk (GP=/root/gp), with links where the scripts look (/dev/shm). Safe to run again after a restart.
cd "$(dirname "$0")"; HERE=$PWD; GP=/root/gp; S=/dev/shm
mkdir -p $GP/{cast/arc,cast/o,cast/tx,cast/bat,cast/textures,img/covers,ph,tex,gtex,bin} $S/tmp $S/gp
for d in cast img ph; do [ -e $S/$d ] || ln -s $GP/$d $S/$d; done
for d in tex gtex; do [ -e $S/gp/$d ] || ln -s $GP/$d $S/gp/$d; done
export TMPDIR=$S/tmp
B=https://imagine-backend-q6e1.onrender.com/generated-games; BT=https://baton.imaginestudio.fun/assets; V=$B/valley-of-the-falling-leaf/assets; W=$B/the-fallen-vale/assets/rebuilt; AR=https://arcadia.imaginestudio.fun/assets/packed
(
echo "$BT/chars/baton/model.glb cast/baton.glb"; echo "$BT/props/club/low.glb cast/club.glb"; echo "$BT/anim/UAL1_Standard.glb cast/ual1.glb"; echo "$BT/anim/UAL2_Standard.glb cast/ual2.glb"
echo "$BT/chars/baton/base_0.jpg cast/tx/baton.jpg"; echo "$BT/props/club/base.jpg cast/tx/club.jpg"; echo "$BT/ui/logo/title_stacked.png cast/bat/title.png"; echo "$BT/ui/logo/corp.png cast/bat/corp.png"
for n in samurai_player:samurai boss_kagehira:kagehira horse:horse; do echo "$V/characters/${n%:*}.glb cast/${n#*:}.glb"; done; echo "$V/props/katana.glb cast/katana.glb"
for n in player knight hound wraith warden soldier spearman; do echo "$W/$n.glb cast/v_$n.glb"; done
for t in knight1Color clothColor FV_Cloak_Color armor_default_color nightmare-color; do echo "$W/textures/$t.png cast/textures/$t.png"; done
for n in house_alchemist house_home_a house_tavern prop_board prop_gate_arch prop_giant_tree prop_great_tree prop_guardian prop_pillar prop_pillar_fallen prop_tower villager_{barley,beige,blue,bunny,feather,fisher,fox,greyhood,merchant,purple,redhood,scarecrow,smith}; do echo "$AR/models/$n.glb cast/arc/$n.glb"; done
for s in arcadia baton-factory meme-royale neetopia a-hundred-blades home-by-six the-hungry-field goodnight-old-hill broken-valley make-hay pixel-zombie-outbreak fable51-minecraft the-fallen-vale cowboy-chicken-shooter deadlight afterlight temple-rush ashen-vow crackpot-canyon skyhop-tower moon-brawl arena-of-embers midnight-parcel hollowcrown meme-race; do echo "https://imaginestudio.fun/play/cases/$s.jpg img/covers/$s.jpg"; done
[ -f more.txt ] && cat more.txt
) | while read u p; do [ -s $GP/$p ] || { mkdir -p $(dirname $GP/$p); echo "$u $GP/$p"; }; done | xargs -r -P 10 -L1 sh -c 'curl -s -f -m 120 -o "$1.part" "$0" && mv "$1.part" "$1" || echo MISS $0'
[ -s $GP/tex/ml_road.png ] || python3 mallart.py
for p in $GP/tex/*.png; do ln -sf $p /root/ep1/tex/; done
( cd $GP && mkdir -p gltf && cd gltf && { [ -d node_modules/three ] || npm i --cache $S/tmp/npm --silent @gltf-transform/core @gltf-transform/extensions meshoptimizer pngjs three; cp -n node_modules/three/examples/jsm/libs/basis/basis_transcoder.js bt.cjs; cp -n node_modules/three/examples/jsm/libs/basis/basis_transcoder.wasm .; } 2>/dev/null
  L=$(for p in $GP/cast/arc/*.glb; do [ -s $GP/cast/o/$(basename $p) ] || echo $p; done); [ -n "$L" ] && node $HERE/web/unpack.mjs $GP/cast/o $L | grep -v ^ok )
ls $GP/cast | wc -l; ls $GP/cast/arc | wc -l; ls $GP/img/covers | wc -l; du -sh $GP
# the room: Poly Haven props and the picture on the monitor
[ $(ls $GP/ph 2>/dev/null | wc -l) -gt 45 ] || { mkdir -p $GP/ph; (cd ../tools; python3 $HERE/web/ph.py) & python3 web/ph2.py & wait; }
[ -s $GP/img/mr0.png ] || (cp web/screen.js $GP/img/mr.js; cd $GP/img && node mr.js)
