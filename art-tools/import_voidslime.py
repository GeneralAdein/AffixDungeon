# Custom import for the void slime: its body is nearly the background colour and it sits on a ground shadow,
# so import_monster.py cannot separate it. Usage: python3 import_voidslime.py 18 48 voidslime
import sys;from PIL import Image;import numpy as np
g=float(sys.argv[1]);F=int(sys.argv[2]);out=sys.argv[3]
a=np.asarray(Image.open('source-art/monsters/voidslime.jpg').convert('RGB')).astype(int)
H,W,_=a.shape;bg=np.median(np.concatenate([a[0],a[-1],a[:,0],a[:,-1]]),0)
d=np.abs(a-bg).sum(2);s=a.sum(2)
fg=d>25; bright=s>230; cyan=(a[:,:,1]>150)&(a[:,:,2]>180)
# shadow: dark pixels below the lowest bright outline pixel in each column
lim=np.full(W,-1)
for x in range(W):
    ys=np.where(bright[900:,x])[0]
    if len(ys): lim[x]=900+ys.max()
from scipy.ndimage import maximum_filter1d
lim=maximum_filter1d(lim,61)
for x in range(W):
    if lim[x]<0: fg[:,x]&=bright[:,x]
    else: fg[lim[x]+1:,x]&=bright[lim[x]+1:,x]
nx,ny=int(W/g),int(H/g);img=np.zeros((ny,nx,4),np.uint8);cym=np.zeros((ny,nx),bool)
for j in range(ny):
  for i in range(nx):
    y0,y1,x0,x1=int(j*g),int((j+1)*g),int(i*g),int((i+1)*g)
    m=fg[y0:y1,x0:x1];b=bright[y0:y1,x0:x1]&m;c=a[y0:y1,x0:x1]
    cy=cyan[y0:y1,x0:x1]
    if cy.mean()>.12: img[j,i,:3]=np.median(c[cy],0);img[j,i,3]=255;cym[j,i]=1
    elif b.mean()>.3: img[j,i,:3]=np.median(c[b],0);img[j,i,3]=255
    elif m.mean()>.5: img[j,i,:3]=np.median(c[m],0);img[j,i,3]=255
im=Image.fromarray(img,'RGBA');bb=im.getbbox();im=im.crop(bb);print(im.size)
al=im.split()[3];q=im.convert('RGB').quantize(24,Image.Quantize.MEDIANCUT,dither=0).convert('RGBA');q.putalpha(al)
qa=np.array(q);cm=Image.fromarray(cym.astype(np.uint8)*255).crop(bb);qa[np.asarray(cm)>0]=(150,235,255,255);q=Image.fromarray(qa);print(int(cym.sum()))
fr=Image.new('RGBA',(F,F));fr.paste(q,((F-q.width)//2,F-q.height),q);fr.save(out+'.png')
bgp=Image.new('RGBA',(F,F),(40,40,46,255));bgp.alpha_composite(fr);bgp.resize((384,384),Image.NEAREST).save(out+'_prev.png')
