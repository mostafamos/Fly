import cv2 as c,numpy as n,ctypes as ct,sys,functools
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from geographiclib.geodesic import Geodesic
from math import *
c.setNumThreads(1)
tex=n.load('tex.npy','r')
draw=ct.CDLL('./globe.so').draw
draw.argtypes=[ct.c_void_p]*3
names='Narita Seoul Ulaanbaatar Istanbul Baku Doha Taipei Da_Nang Haneda Manila Bali Shanghai Bangkok'.replace('_','-').split()
names[7]='Da Nang'
codes='NRT ICN UBN IST GYD DOH TPE DAD HND MNL DPS PVG BKK'.split()
ll=[(35.772,140.393),(37.46,126.44),(47.647,106.82),(41.275,28.752),(40.467,50.047),(25.273,51.608),(25.078,121.233),(16.044,108.199),(35.55,139.78),(14.509,121.02),(-8.748,115.167),(31.145,121.808),(13.69,100.75)]
def xyz(lat,lon):
 a,b=map(radians,(lat,lon));return n.array([cos(a)*cos(b),cos(a)*sin(b),sin(a)])
P=n.array([xyz(*p) for p in ll])
def unit(a):return a/n.linalg.norm(a,axis=-1,keepdims=True)
legs=[]
for seq in [[0,1,2,3,4,5,0,6,7,0],[8,9,8],[0,10,0,11,0,12,0]]:
 for a,b in zip(seq,seq[1:]):
  km=Geodesic.WGS84.Inverse(*ll[a],*ll[b])['s12']/1000
  legs.append((a,b,km))
total=sum(k for a,b,k in legs)
print(round(total),file=sys.stderr)
def smooth(t):
 t=max(0,min(t,1));return t*t*(3-2*t)
def route(i,t):
 a,b,k=legs[i];A,B=P[a],P[b];ang=acos(A@B)
 p=(n.sin((1-t)*ang)*A+n.sin(t*ang)*B)/sin(ang)
 h=min(.119,.022+.104*ang)*n.sin(pi*t)
 return p,p*(1+h)+unit(n.cross(A,B))*h*.37
paths=[route(i,n.linspace(0,1,121)[:,None])[1] for i in range(17)]
@functools.lru_cache(None)
def label(s,size):
 font=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',size)
 mask=Image.new('L',(int(font.getlength(s))+44,size+50))
 ImageDraw.Draw(mask).text((22,18),s,255,font,anchor='lt')
 g=n.array(mask.filter(ImageFilter.GaussianBlur(5))).astype('f')/255
 m=n.array(mask).astype('f')/255
 return m[:,:,None],((1-m)*n.exp(-4*g))[:,:,None]
def txt(s,y,size,alpha=1,x=540):
 if alpha<=0:return
 m,g=label(s,size);h,w=m.shape[:2];x=int(max(15,min(1065-w,x-w/2)));y=int(y-h/2)
 roi=im[y:y+h,x:x+w]
 roi[:]=roi*(1-alpha+alpha*g)+255*alpha*m
def plane(i,t,scale,opacity):
 global im
 p,q=route(i,t)
 F=unit(route(i,t+.001)[1]-route(i,t-.001)[1])
 R=unit(n.cross(F,p));U=n.cross(R,F)
 bank=.24*sin(2*pi*t)
 R,U=R*cos(bank)+U*sin(bank),U*cos(bank)-R*sin(bank)
 base=im.copy() if opacity<1 else None
 for shadow in [True,False]:
  pos=unit(p-N*.057*sin(pi*t)) if shadow else q
  L=scale*((pos-eye)@D)/1500
  def point(x,y,z=0):
   v=x*F+y*R+z*U
   if shadow:v=v-p*(v@p)
   return tuple(n.rint(proj(pos+L*v)).astype(int))
  def poly(col,*pts):c.fillConvexPoly(im,n.array([point(*v) for v in pts],n.int32),col if not shadow else (15,18,26),c.LINE_AA)
  if shadow:orig=im.copy()
  for s in [-1,1]:
   poly((218,215,209),(30,0),(-37,s*98,7),(-49,s*98,7),(-25,s*19),(-30,0))
   poly((255,254,248),(30,0),(-37,s*98,7),(-41,s*98,7),(4,0))
   poly((236,231,224),(-63,0),(-89,s*37,5),(-98,s*37,5),(-88,0))
   for w,col in [(9,(134,122,105)),(6,(233,227,214)),(3,(255,255,251))]:
    poly(col,(21,s*34-w,-5),(21,s*34+w,-5),(-10,s*34+w,-5),(-10,s*34-w,-5))
   c.line(im,point(22,s*28,-5),point(22,s*40,-5),(45,34,27),max(1,int(4*scale)),16)
  for w,z,col in [(1,0,(158,146,131)),(.94,4,(229,225,222)),(.79,7,(255,254,248))]:
   shape=[(102,0,z),(97,6*w,z),(85,11*w,z),(69,12*w,z),(-54,12*w,z),(-96,3*w,z)]
   poly(col,*(shape+[(x,-y,z) for x,y,z in shape[::-1]]))
  poly((65,46,29),(94,0,8),(89,9,8),(84,9,8),(87,0,10),(84,-9,8),(89,-9,8))
  for s in [-1,1]:
   for x in range(-47,73,6):c.circle(im,point(x,s*10,6),max(1,int(scale*1.45)),(96,76,56),-1,16)
  poly((211,86,25),(-56,0,9),(-88,0,39),(-99,0,39),(-91,0,5))
  if shadow:c.addWeighted(orig,.61,im,.39,0,im)
 if base is not None:c.addWeighted(base,1-opacity,im,opacity,0,im)
def proj(v):
 z=v-eye
 return n.stack([540+1500*(z@E)/(z@D),960-1500*(z@N)/(z@D)],axis=-1)
im=n.empty((1920,1080,3),n.uint8)
def frame(i,f):
 global eye,E,N,D
 a,b,k=legs[i];t=smooth(f/68);lift=sin(pi*t)
 end=smooth((f-96)/83) if i==16 else 0
 center=route(i,t)[0]
 if i in [8,10]:center=unit(center+(P[legs[i+1][0]]-P[b])*smooth((f-84)/14))
 center=unit(center*(1-end)+xyz(30,89)*end)
 dist=.298+(.18+k/11000)*lift+3.12*end
 tilt=.63-.17*lift-.56*end
 E=unit(n.cross([0,0,1],center));north=n.cross(center,E)
 D=sin(tilt)*north-cos(tilt)*center;N=cos(tilt)*north+sin(tilt)*center
 eye=center-D*dist
 mat=n.r_[eye,E,N,D,eye@eye-1]
 draw(tex.ctypes.data,im.ctypes.data,mat.ctypes.data)
 visited=set()
 for j in range(i+1):
  v=paths[j] if j<i else n.vstack([paths[j][:int(t*120)+1],route(i,t)[1]])
  ray=v-eye; near=eye+ray*n.clip(-(ray@eye)/n.sum(ray*ray,axis=1),0,1)[:,None]; visible=n.sum(near*near,axis=1)>.9999999
  pt=n.rint(proj(v)).astype(n.int32)
  width=round(8-4*end)
  for part in n.split(pt[visible],n.where(n.diff(n.where(visible)[0])>1)[0]+1):
   if len(part)>1:
    for color,w in [((39,19,63),width+4),((46,38,240),width),((98,101,255),max(1,width//3))]:c.polylines(im,[part],False,color,w,16)
  visited.add(legs[j][0])
  if j<i or t>.7:visited.add(legs[j][1])
 for j in visited:
  if P[j]@eye>1:
   loc=tuple(n.rint(proj(P[j])).astype(int))
   for rad,color in [(10,(30,23,42)),(7,(255,255,255))]:c.circle(im,loc,rad,color,-1,16)
 if f<93:plane(i,t,.32+.89*sqrt(lift),(1-smooth((f-81)/12))*(smooth((f+1)/6) if i else 1))
 fade=1-smooth((f-90)/10)
 txt(('2025' if i<6 else '2026')+'     /     '+codes[a]+'   →   '+codes[b],222,40,fade)
 if f<22:txt(names[a],830,62,1-smooth((f-2)/18))
 if f>49:
  txt(names[b],830,65,smooth((f-49)/15)*fade)
  txt(f'+{k:,.0f} km',1160,74,smooth((f-61)/10)*fade)
 if end:
  txt('2025   —   2026',285,46,end)
  txt(f'{total:,.0f} km',1500,102,end)
  txt('17 FLIGHTS     /     6 TRIPS',1612,38,end)
 return im
if len(sys.argv)>1:
 for i,f in [(2,32),(0,77),(16,190),(14,36),(6,39)]:
  c.imwrite(f'{i}.jpg',c.resize(frame(i,f),(405,720),interpolation=c.INTER_AREA))
else:
 for i in range(17):
  print(i,file=sys.stderr)
  for f in range(-17 if i==0 else 0,243 if i==16 else 100):sys.stdout.buffer.write(frame(i,f).data)
