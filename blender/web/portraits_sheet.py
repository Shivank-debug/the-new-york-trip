from PIL import Image
L=[f'web/out/{a}_{m}.png' for a in('portrait','painting') for m in('classic','dramatic','silly')];s=Image.new('RGB',(1800,1500))
[s.paste(Image.open(f).convert('RGB').resize((600,750)),((k%3)*600,(k//3)*750)) for k,f in enumerate(L)];s.save('web/out/portraits.png')
