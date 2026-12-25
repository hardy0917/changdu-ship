import glob,os
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); O=os.path.join(R,'web/public/thumbs'); os.makedirs(O,exist_ok=True)
for f in glob.glob(os.path.join(R,'blender/preview/D??_hero.png'))+glob.glob(os.path.join(R,'blender/preview/E??_hero.png')):
    im=Image.open(f).convert('RGB'); w,h=im.size; im.crop((int(w*.08),int(h*.06),int(w*.92),int(h*.94))).resize((720,430),Image.LANCZOS).save(os.path.join(O,os.path.basename(f)[:3]+'.jpg'),quality=84); print(f[-12:])
