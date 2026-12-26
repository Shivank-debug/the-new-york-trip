cd /d/MyEdits/new-york-trip/blender; rm -f web/out/s_$1_*.png; bash run.sh web/sheet.py "$@" | grep -iE "error|line "
python -c "
from PIL import Image;import glob,sys
f=sorted(glob.glob('web/out/s_$1_*.png'));I=[Image.open(x).convert('RGB') for x in f];w,h=I[0].size;n=min(8,len(I));r=-(-len(I)//n);s=Image.new('RGB',(w*n,h*r))
[s.paste(im,(i%n*w,i//n*h)) for i,im in enumerate(I)];s.save('web/out/$2.png')"
