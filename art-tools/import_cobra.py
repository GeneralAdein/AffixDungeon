# Custom import for the cobra: drops the magenta background and the ground shadow under the coil.
# Usage: python3 import_cobra.py GRID FRAME OUT   (e.g. 21 48 cobra)
import sys;from PIL import Image;import numpy as np
g=float(sys.argv[1]);F=int(sys.argv[2]);out=sys.argv[3]
a=np.asarray(Image.open('source-art/monsters/cobra.jpg').convert('RGB')).astype(int)
H,W,_=a.shape;bg=np.median(np.concatenate([a[0],a[-1],a[:,0],a[:,-1]]),0)
d=np.abs(a-bg).sum(2)
fg=d>45
yy=np.arange(H)[:,None]
fg&=~((a[:,:,0]>a[:,:,1]+8)&(yy>900))   # the reddish ground shadow; the mouth (also red) is near the top
nx,ny=int(W/g),int(H/g);img=np.zeros((ny,nx,4),np.uint8)
for j in range(ny):
  for i in range(nx):
    y0,y1,x0,x1=int(j*g),int((j+1)*g),int(i*g),int((i+1)*g)
    m=fg[y0:y1,x0:x1];c=a[y0:y1,x0:x1]
    R,G,B=c[...,0],c[...,1],c[...,2]
    feat=[(R>130)&(G>130)&m, (R>G+50)&m&(y1<700)]   # pale eye / belly bands, red mouth
    hit=[f for f in feat if f.mean()>.12]
    if hit: img[j,i,:3]=np.median(c[hit[0]],0);img[j,i,3]=255
    elif m.mean()>.45: img[j,i,:3]=np.median(c[m],0);img[j,i,3]=255
    elif m.mean()>.15:  # thin features (tongue, fangs, eye): keep their most distinct pixel
        k=np.argmax(d[y0:y1,x0:x1]*m);img[j,i,:3]=c.reshape(-1,3)[k];img[j,i,3]=255
im=Image.fromarray(img,'RGBA');bb=im.getbbox();im=im.crop(bb);print(im.size)
al=im.split()[3];q=im.convert('RGB').quantize(24,Image.Quantize.MEDIANCUT,dither=0).convert('RGBA');q.putalpha(al)
fr=Image.new('RGBA',(F,F));fr.paste(q,((F-q.width)//2,F-q.height),q);fr.save(out+'.png')
bgp=Image.new('RGBA',(F,F),(40,40,46,255));bgp.alpha_composite(fr);bgp.resize((384,384),Image.NEAREST).save(out+'_prev.png')
