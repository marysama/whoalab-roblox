import sys, glob
from PIL import Image, ImageDraw, ImageFont
def font(sz):
 for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
  try: return ImageFont.truetype(p,sz)
  except: pass
 return ImageFont.load_default()
for path in sorted(glob.glob(sys.argv[1])):
 im=Image.open(path).convert("RGB"); w,h=im.size; d=ImageDraw.Draw(im)
 for txt,y,sz,fill in [("FALLING UP?!",28,86,(255,255,255)),("CLIMBS!",h-128,92,(255,214,0))]:
  f=font(sz); tw=d.textlength(txt,font=f)
  d.text(((w-tw)/2,y),txt,font=f,fill=fill,stroke_width=10,stroke_fill=(10,32,84))
 im.save(path)
print("overlay done")
