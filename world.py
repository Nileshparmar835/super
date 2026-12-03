"""Procedural, textured street and newsroom. Y is up. Camera basis is shared by actors and meshes."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import random,math,ctypes as C,numpy as np,os,subprocess,sys
from functools import lru_cache
from pathlib import Path
from math import sin,cos,pi
lib='raster.dll' if os.name=='nt' else 'raster.dylib' if sys.platform=='darwin' else 'raster.so'
if not Path(lib).exists() or Path(lib).stat().st_mtime<Path('raster.cpp').stat().st_mtime:subprocess.run(['g++','-std=c++17','-O3','-shared','-fPIC','raster.cpp','-o',lib],check=True)
paint=C.CDLL(str(Path(lib).resolve())).paint
paint.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_float];paint.restype=None
@lru_cache(None)
def font(n):return ImageFont.truetype('assets/OpenSans-ExtraBold.ttf',n)
def label(d,p,s,n,c):d.text(p,s,fill=c,font=font(n),anchor='mm')
def grad(w,h,a,b):
 return Image.fromarray(np.broadcast_to(np.linspace(a,b,h).astype('uint8')[:,None,:],(h,w,3)).copy())
def texture(a,seed=0,noise=4):
 b=np.array(a.convert('RGBA'));b[:,:,:3]=np.clip(b[:,:,:3].astype('int16')+np.random.default_rng(seed).normal(0,noise,(*b.shape[:2],1)),0,255);return b
def surface(kind,city):
 R=random.Random(6);a=Image.new('RGB',(512,512),'#615759');d=ImageDraw.Draw(a)
 if kind=='paving':
  for j in range(16):
   for i in range(-1,9):
    x=i*64+(j%2)*32;y=j*32;v=R.randrange(132,182)
    d.rounded_rectangle((x,y,x+62,y+30),5,(v+21,v+10,v),outline=(v+42,v+30,v+21),width=2)
 elif kind=='wood':
  for i in range(10):
   x=i*53;v=R.randrange(71,120);d.rectangle((x,0,x+51,512),(v+26,v-8,v-35))
   for _ in range(24):
    u=x+R.randint(0,50);y=R.randrange(512);d.line((u,y,u+1,y+R.randrange(10,215)),(v+R.randrange(2,40),v-14,v-36))
 elif kind=='panel':
  d.rectangle((0,0,511,511),'#174850')
  for j in range(4):
   for k,c in [(0,'#112b34'),(6,'#2d6970'),(12,'#113039')]:d.rectangle((j*128+k,10+k,(j+1)*128-k,502-k),outline=c,width=4)
 elif kind=='book':
  for j in range(4):
   d.rectangle((0,j*128,512,j*128+124),'#261d26');x=0
   while x<512:
    w=R.randrange(10,31);h=R.randrange(78,114);y=j*128+118;c=R.choice(['#a43b2c','#285159','#ba7733','#815038','#514358','#82363a','#487565'])
    d.rectangle((x,y-h,x+w,y),c,outline='#342727',width=2)
    for off in [7,11,h-12]:d.line((x+3,y-off,x+w-3,y-off),'#e8b670',2)
    x+=w
   d.rectangle((0,j*128+119,511,j*128+127),'#885036')
 elif kind=='wall':
  d.rectangle((0,0,511,511),['#f4cf99','#d77a4b','#7692af','#8ed1bf'][city])
  for j in range(8):d.line((0,64*j,511,64*j),'#88645b',1)
 elif kind=='window':
  a=grad(512,512,(40,55,81),(255,192,115)) if city!=2 else grad(512,512,(253,145,64),(255,234,145));d=ImageDraw.Draw(a)
  for x in [0,245,490]:d.rectangle((x,0,x+22,512),'#292d3e')
  for y in [0,144,490]:d.rectangle((0,y,512,y+20),'#392f38')
  for j in range(12):d.line((25+j*6,25,25+j*2,489),'#d8a877',4);d.line((486-j*6,25,486-j*2,489),'#d8a877',4)
 elif kind=='landmark':
  a=Image.new('RGBA',(512,512));d=ImageDraw.Draw(a);c='#333447'
  if city==0:
   for k in range(2):
    h=1-2*k
    for i in range(25):
     def beam(j,q):return (256+h*(4+187*(j/25)**2.8+q*(5+j*1.32)),20+j*19.6)
     for q in [0,1]:d.line((beam(i,q),beam(i+1,q)),c,6)
     d.line((beam(i,0),beam(i+1,1)),c,3);d.line((beam(i,1),beam(i+1,0)),c,3)
   for y,w in [(329,84),(416,150),(64,20)]:d.rectangle((256-w,y,256+w,y+12),c)
   d.line((256,0,256,54),c,5);d.arc((87,426,425,610),180,360,c,13)
  elif city==1:
   d.rectangle((0,188,512,512),'#bf7859')
   for j in range(3):
    for k in range(7):
     x=10+k*73;y=204+j*103;d.rounded_rectangle((x,y,x+48,y+102),22,'#5a3434');d.rectangle((x,y+38,x+48,y+98),'#633c3b')
    d.line((0,y-12,512,y-12),'#ffe1ac',7)
  else:
   d.polygon([(242,512),(251,114),(261,114),(270,512)],'#413959');d.line((256,18,256,131),'#4b3040',5)
   for i in range(5):d.line((256,15+i*18,256,24+i*18),'#ff594f',6)
   d.ellipse((219,117,293,173),'#403b55');d.rectangle((219,141,293,149),'#febd6d')
 elif kind=='clock':
  a=Image.new('RGBA',(512,512));d=ImageDraw.Draw(a);d.ellipse((0,0,511,511),'#272735');d.ellipse((19,19,493,493),'#ffdb86',outline='#c48a37',width=12)
  for i in range(12):
   u=pi*i/6;d.line((256+184*sin(u),256-184*cos(u),256+207*sin(u),256-207*cos(u)),'#292534',10)
  d.line((133,187,256,256,315,98),'#261d26',15)
 elif kind=='leaf':
  a=Image.new('RGBA',(512,512));d=ImageDraw.Draw(a)
  for i in range(500):
   x=R.gauss(256,86);y=R.gauss(242,91);r=R.randrange(7,37)
   if (x-256)**2+(y-256)**2<210**2:d.ellipse((x-r,y-r,x+r,y+r),R.choice(['#9e4926','#d9741c','#aa3124','#e7a337','#ee903a'] if city==0 else ['#345b45','#53834e','#92a64c','#245340']))
 elif kind=='sign':
  d.rectangle((0,0,511,511),'#123a48');d.rectangle((11,10,500,501),outline='#ffd981',width=8)
  for j,c in enumerate(['HOTEL','ROMA','HOTEL','CLINIC'][city]):label(d,(256,54+j*81),c,77,'#ffe7a3')
 return texture(a,city,3)
class Set:
 def __init__(s,city):
  s.city=city;s.T=[];s.M={};s.Q=[];s.lights=[]
  def tid(c):
   if c not in s.M:
    s.M[c]=len(s.T);s.T.append(texture(Image.new('RGB',(8,8),c),noise=0) if c.startswith('#') else surface(c,city))
   return s.M[c]
  def Q(a,b,c,d,col,f=1,U=1,V=1):s.Q.append([*a,*b,*c,*d,tid(col),f,U,V])
  def wall(x,y,z,w,h,c,f=1):Q((x-w/2,y+h,z),(x+w/2,y+h,z),(x+w/2,y,z),(x-w/2,y,z),c,f)
  def side(x,y,z,w,h,c,f=1):Q((x,y+h,z-w/2),(x,y+h,z+w/2),(x,y,z+w/2),(x,y,z-w/2),c,f)
  def box(x,y,z,w,h,l,c,f=1):
   wall(x,y,z+l/2,w,h,c,f);side(x-w/2,y,z,l,h,c,.81*f);side(x+w/2,y,z,l,h,c,.68*f)
   Q((x-w/2,y+h,z-l/2),(x+w/2,y+h,z-l/2),(x+w/2,y+h,z+l/2),(x-w/2,y+h,z+l/2),c,1.12*f)
  def floor(w,l,y,c,n):Q((-w,y,-l),(w,y,-l),(w,y,l),(-w,y,l),c,1,n,n*l/w)
  dark='#243045';brass='#c28840';cream='#f8dbad';wood='#693b31'
  if city<4:
   floor(12,36,0,'paving',6)
   for sign in [-1,1]:
    X=lambda x:x*sign
    for i in range(6):
     z=3-6*i;shade=(1 if sign==1 else .81)*(.94+.06*cos(i*4))
     for j in range(3):
      y=j*3.25
      side(X(4.1),y,z,6,3.25,'wall',shade)
      for k in [-1.5,1.5]:
       zz=z+k
       box(X(4.01),y+.43,zz,.22,2.4,1.81,cream,shade)
       side(X(3.88),y+.54,zz,1.55,2.18,'window')
       box(X(3.86),y+.41,zz,.39,.13,1.98,cream)
       if j==1:
        box(X(3.62),y+.34,zz,.8,.1,2.46,dark)
        for l in range(10):box(X(3.26),y+.42,zz-1.08+l*.24,.035,.74,.042,dark)
        box(X(3.26),y+1.16,zz,.068,.06,2.4,dark)
      box(X(3.99),y+3.1,z,.42,.15,6,cream,shade)
     box(X(4.5),9.75,z,1.77,1.12,5.92,dark)
     box(X(4.23),10.63,z+1.5,.5,1.28,.71,wood)
     for k in range(12):
      zz=z-2.75+k*.5;c=(['#b72f33','#138676','#234567','#067d83'][city] if k%2 else cream)
      Q((X(4),3.1,zz-.25),(X(4),3.1,zz+.25),(X(2.98),2.73,zz+.25),(X(2.98),2.73,zz-.25),c)
      side(X(2.98),2.48,zz,.5,.25,c)
     box(X(3.92),0,z+2.92,.48,9.74,.18,cream,.82)
     if i in [1,3,5]:
      wall(X(3.26),3.22,z,1.06,3.2,'sign')
      box(X(2.65),0,z+1,.12,3.3,.12,dark);box(X(2.65),0,z+1,.32,.32,.32,dark)
      box(X(2.65),3.17,z+1,.42,.63,.42,'#ffde85');box(X(2.65),3.8,z+1,.57,.1,.56,dark)
      s.lights.append((X(2.65),3.46,z+1))
     else:
      box(X(2.7),0,z,.55,.65,.55,wood);box(X(2.7),.55,z,.11,1.3,.11,wood);wall(X(2.7),1.03,z,2,2.3,'leaf')
    box(X(3.5),0,-9,3,.12,43,'#baa896')
   for x in range(-3,4):box(x*1.25,0,-24,1.26,6+cos(x*4)*2,1,'wall',.72)
   if city!=3:wall(0,3,-23.9,11 if city!=1 else 15,17 if city!=1 else 16,'landmark')
   else:box(0,0,-25,3,10,3,'wall');wall(0,6.85,-23.43,2.5,2.5,'clock')
   for i in range(14 if city==3 else 0):box(0,10+.35*i,-25,3-.208*i,.36,3-.208*i,dark)
  else:
   floor(9,9,0,'wood',5)
   for j in [-1,0,1]:
    x=j*3.5;wall(x,0,-3,3.5,5,'panel')
    if j:wall(x,.34,-2.94,3.25,3.8,'book')
    else:
     for l in range(3):wall((l-1)*1.04,1.05,-2.96,.98,2.8,'window')
     box(0,.88,-2.96,3.3,.16,.42,wood)
    box(x-1.72,0,-2.92,.15,4.5,.29,wood)
   for j in [-1,1]:
    side(j*4,0,0,7,5,'book');box(j*1.92,0,-1.9,.94,.88,.94,wood);box(j*1.92,.87,-1.9,1.05,.086,1.06,brass)
    box(j*1.92,.95,-1.9,.067,.83,.067,brass);box(j*1.92,1.5,-1.9,.62,.45,.52,'#ffcf75');s.lights.append((j*1.92,1.7,-1.9))
    for k in range(6):box(j*1.48,.04+k*.084,-1.22,.6,.08,.49,[wood,brass,dark][k%3])
   wall(0,2.47,-2.71,.9,.9,'clock')
  s.q=np.array(s.Q,np.float32);s.ptr=np.array([a.ctypes.data for a in s.T],np.uintp);s.size=np.array([(a.shape[1],a.shape[0]) for a in s.T],np.int32)
  sky=[((64,138,222),(255,213,159)),((56,154,210),(255,205,124)),((23,25,76),(178,108,152)),((56,174,206),(255,226,179)),((81,47,40),(207,145,92))][city]
  s.sky=np.array(grad(900,1600,*sky));s.fog=sky[1]
 def render(s,pos,aim,lens=890):
  p=np.array(pos);z=np.array(aim)-p;z=z/np.linalg.norm(z);x=np.cross(z,[0,1,0]);x=x/np.linalg.norm(x);y=np.cross(x,z);s.cam=np.array([*p,*x,*y,*z,lens*1.25,*s.fog],np.float32)
  out=s.sky.copy();paint(out.ctypes.data,900,1600,s.q.ctypes.data,len(s.q),s.cam.ctypes.data,s.ptr.ctypes.data,s.size.ctypes.data,.023 if s.city!=4 else .007)
  return Image.fromarray(out).resize((720,1280),Image.Resampling.BILINEAR)
 def project(s,p):
  a=s.cam;u,v,z=a[3:12].reshape(3,3)@(np.array(p)-a[:3]);k=a[12]*.8/max(.01,z);return 360+u*k,640-v*k,k
