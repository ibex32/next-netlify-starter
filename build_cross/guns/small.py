import sys; from PIL import Image
n=sys.argv[1]; A='/home/claude/trench/site/art/prop_'+n
for s in('_n','_o'): i=Image.open(A+s+'.webp').convert('RGB'); i.resize((1024,1024),Image.LANCZOS).save(A+s+'.webp',quality=86,method=6)
