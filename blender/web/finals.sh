cd /d/MyEdits/new-york-trip/blender
while tasklist | grep -qi blender; do sleep 3; done
bash run.sh web/booth.py final in; bash run.sh web/booth.py final; bash run.sh web/cafe.py final
for t in sunset dusk night; do bash run.sh web/skyline.py final $t; done; echo FINALS DONE
