# rebuild the web characters: bash web/all.sh [shivank krishna]
cd /d/MyEdits/new-york-trip/blender
for k in ${@:-shivank krishna}; do bash run.sh web/mesh.py $k | grep -E "TRIS|Error|line|cleaned|teeth"; bash run.sh web/hair.py $k | grep -E "HAIR|Error|line"; bash run.sh web/rig.py $k all | grep -E "TOTAL|Error|EXPORTED|line [0-9]+, in"; done
