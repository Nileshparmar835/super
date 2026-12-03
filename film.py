from world import *
from actors import *
from PIL import ImageEnhance,ImageChops
import json,wave,bisect,io
beats=json.load(open('output/beats.json'));words=json.load(open('output/words.json'))
with wave.open('output/narration.wav') as w:T=w.getnframes()/w.getframerate()
cuts=[0,1.94,3.35,4.91,5.97,6.83,7.94,9.81,12.55,14.3,16.29,18.04,19.91,20.91,22.03,23.86,25.01,26.14,27.24,28.85,30.16,32.57,34.05,35.34,37.09,38.86,41.05,42.45,44.47,46.47,49.69,52.12,53.58,55.93,57.41,58.87,T]
def sat(x):return max(0,min(1,x))
def ease(x):x=sat(x);return x*x*(3-2*x)
def text(im,x,y,t,n=42,c='white',outline=0,anchor='mm'):
 d=ImageDraw.Draw(im);d.text((round(x),round(y)),t,font=font(n),fill=c,anchor=anchor,stroke_width=outline,stroke_fill='#19121a')
def paste(a,b,x,y):a.paste(b,(int(x-b.width/2),int(y-b.height/2)),b if b.mode=='RGBA' else None)
def makegroups():
 groups=[]
 for j,b in enumerate(beats):
  w=[a.copy() for a in words if b['start']<=a['start']<=b['speech_end']]
  for k,a in enumerate(w):
   if a['text']=='H' and [q['text'] for q in w[k:k+3]]==['H','I','V']:w[k:k+3]=[dict(text='HIV',start=a['start'],end=w[k+2]['end'])]
  while w:
   g=[w.pop(0)]
   while w and len(g)<3 and not g[-1]['text'].endswith(('.',',','?','!')) and len(' '.join(a['text'] for a in g+[w[0]]))<=14 and (len(g)==1 or len(g[-1]['text'])<4):g.append(w.pop(0))
   groups.append((g[0]['start'],g[-1]['end'],' '.join(x['text'] for x in g)))
 return groups
groups=makegroups()
@lru_cache(5)
def world(i):return Set(i)
@lru_cache(1)
def bloom():
 y,x=np.ogrid[-1:1:256j,-1:1:256j];a=Image.new('RGBA',(256,256),(255,190,61));a.putalpha(Image.fromarray((np.exp(-5*(x*x+y*y))*125).astype('uint8')));return a
@lru_cache(1)
def shade():
 y,x=np.ogrid[-1:1:1280j,-1:1:720j];return Image.fromarray(np.clip(259-28*(x*x+y*y)**1.5,0,255).astype('uint8')).convert('RGB')
def scene(j,cam,aim=(0,1,0),lens=900,soft=0):
 s=world(j);a=s.render(cam,aim,lens)
 if soft:a=a.filter(ImageFilter.GaussianBlur(soft))
 for p in s.lights:
  x,y,k=s.project(p)
  if -90<x<810 and -90<y<1370 and k<600:
   w=max(8,int(k*1.83));paste(a,bloom().resize((w,w)),x,y)
 if j==2:a=ImageChops.multiply(a,Image.new('RGB',a.size,(181,197,244)))
 return a
def person(a,j,t,id,x=0,z=0,**kw):
 s=world(j);X,Y,k=s.project((x,0,z));h=k*1.85/400
 if Y<1400 and -200<X<920:
  shadow(a,X,Y,89*h)
  sh=Image.new('RGBA',(370,84));ImageDraw.Draw(sh).polygon([(16,60),(309,9),(351,27),(37,75)],fill=(36,22,35,76));sh=sh.filter(ImageFilter.GaussianBlur(5));sh=sh.resize((max(1,int(327*h)),max(1,int(83*h))));paste(a,sh,X+h*138,Y-h*22)
 actor(a,X,Y,h,t,id,**kw)
def portrait(a,x=357,y=931,z=1.52):
 actor(a,x,y,z,1.31,0,'smile','pocket',still=True)
@lru_cache(8)
def photo(j):
 a=scene(j,(.1,1.1,3.1),(0,1.08,0),985,1.4)
 portrait(a);return a
def card(j,w,ang=0):
 a=photo(j).crop((0,156,720,1010)).resize((w,int(1.18*w)));b=Image.new('RGB',(w+24,a.height+73),'#fff8e5');b.paste(a,(12,12));text(b,b.width/2,b.height-34,['PARIS','ROME','BERLIN'][j],max(16,int(w*.079)),'#35252a')
 return b.convert('RGBA').rotate(ang,Image.Resampling.BICUBIC,expand=True)
def zoom(a,x,y,k,ox=360,oy=584):
 b=(x-ox/k,y-oy/k,x+(720-ox)/k,y+(1280-oy)/k)
 return a.transform((720,1280),Image.Transform.EXTENT,b,Image.Resampling.BICUBIC,fillcolor='#e1ba85')
def detail(j,k,bx=451,by=660):
 # Repaint the vector model in macro view so the wing stays legible.
 a=photo(j).filter(ImageFilter.GaussianBlur(6));a=zoom(a,bx,by,k)
 portrait(a,360+(357-bx)*k,584+(931-by)*k,1.52*k);return a
def sticker(a,x,y,txt,col,sz=38,angle=-8):
 w=int(font(sz).getlength(txt)+46);p=Image.new('RGBA',(w,sz+35));d=ImageDraw.Draw(p);d.rounded_rectangle((3,3,w-4,p.height-4),9,col,outline='white',width=3);text(p,w/2,p.height/2-2,txt,sz);paste(a,p.rotate(angle,Image.Resampling.BICUBIC,expand=True),x,y)
@lru_cache(1)
def paper():
 p=Image.new('RGB',(660,861),'#fff2d9');d=ImageDraw.Draw(p);text(p,330,63,'THE EVENING POST',54,'#291e27');d.rectangle((24,116,636,124),fill='#312936')
 text(p,330,163,'A RUMOR SPREADS',49,'#a11d2b');text(p,330,223,'HIV • THREE CITIES',48,'#261d29')
 p.paste(photo(0).crop((40,180,680,960)).resize((383,465)),(28,279))
 for j in range(28):d.rectangle((431,280+j*17,621-(j%4)*12,287+j*17),fill='#94877c')
 for j in range(4):d.rectangle((28,766+j*17,620-j*11,773+j*17),fill='#998a79')
 return p
def sign(a,x,y,k):
 p=Image.new('RGB',(350,475),'#fff9e9');d=ImageDraw.Draw(p);d.rectangle((5,5,344,469),outline='#176668',width=10);d.rectangle((15,15,335,109),'#15605d');text(p,175,59,'CLINIC',47)
 d.rectangle((153,129,197,236),'#c32d42');d.rectangle((121,161,229,205),'#c32d42')
 for v,st,n in [(275,'FREE',51),(345,'HIV',71),(417,'TESTS',52)]:text(p,175,v,st,n,'#155355')
 w=int(350*k);h=int(475*k);d=ImageDraw.Draw(a);d.line((x,y,x,y+h*.86),'#4d372f',max(1,int(17*k)));paste(a,p.resize((w,h)),x,y)
def frame(t):
 i=min(len(cuts)-2,bisect.bisect_right(cuts,t)-1);v=t-cuts[i];u=v/(cuts[i+1]-cuts[i]);e=ease(u)
 if i==0:
  a=scene(0,(1.25-1.35*e,1.75-.89*e,5.4-2*e),(0,1.08,0),900)
  for n,x in [(2,-.94),(3,.94),(1,0)]:person(a,0,t,n,x,.15 if n==1 else -.17,mood='smug' if n==1 else 'doubt',action='phone' if n!=1 else 'shrug',face=-1 if n==3 else 1,talk=True)
 elif i==1:
  a=scene(2,(-.6+.85*e,1.35,2.82-.55*e),(0,1.18,0),880,1.5);person(a,2,t,1,mood='smug',action='phone',talk=True)
 elif i==2:
  a=scene(0,(.65-.85*u,1.1,3.53-u),(0,1.25,0),895,1);person(a,0,t,0,mood='doubt',action='pocket',walk=.65,z=.11*u)
 elif 3<=i<=5:
  j=i-3;a=scene(j,(-.32+.51*u,1.02,4.55-1.13*u),(0,1.4,0),922);person(a,j,t,j+1,mood=['smug','surprise','doubt'][j],action='phone',talk=True)
  sticker(a,360,261,['PARIS','ROME','BERLIN'][j],'#1c344d',42,0)
 elif i in [6,7,9]:
  a=scene(4,(.4-u*.6,1.45,2.8),(0,1.15,0),880,5)
  k=(.59+.32*ease(v*2)) if i==6 else 1.0+.17*e if i==7 else .91
  b=paper().resize((int(660*k),int(861*k))).convert('RGBA').rotate(-9+7*e if i==6 else -3,Image.Resampling.BICUBIC,expand=True);paste(a,b,360,588 if i!=7 else 709)
  if i==9:sticker(a,366,564,'FABRICATED','#bc222d',int(52+16*ease(4*u)),-13)
 elif i in [8,10,15,25,31]:
  wide=i in [10,25];a=scene(4,(-.62+1.16*e,1.41,3.94-1.07*e if wide else 2.08-.38*e),(0,1.06 if wide else 1.37,0),895,1 if wide else 2.6)
  person(a,4,t,4,x=(-.61+.65*e if wide else 0),mood='surprise' if i==8 or (i==15 and u>.5) else 'think',action='phone' if i in [10,31] else 'chin',walk=1-e if wide else 0,talk=i in [10,31])
 elif i in [11,21]:
  a=scene(4,(.2,1.94,3.6),(0,.62,0),940,4)
  for j in range(3):
   f=ease((v-.42*j)*2.6);x=360+(j-1)*(136 if i==11 else 66);y=508+66*abs(j-1)+1200*(1-f)
   if f>0:paste(a,card(j,375 if i==11 else 410,14-14*j if i==11 else 7-j*5),x,y)
 elif i in [12,13,14]:
  j=i-12;a=scene(4,(0,1,4),soft=4);paste(a,card(j,int(493+67*e),6-j*6),360,496)
 elif i in [16,17,18,19,20,22,23,24]:
  j=(int(v*2.1)%3 if i in [18,23] else 1)
  if i==16:a=detail(j,1.26+4.74*e,390+61*e,555+105*e)
  elif i in [17,18,19,20]:
   a=detail(j,9.4+2.1*e if i!=18 else 6.4)
   if i>=19:
    p=Pen(a,0,0,1);p.arc(305,494,74,111,-90,int(-89+360*min(1,v*2.2)),'#d32437',9)
    if i==20:p.l([(117,311),(243,404),(200,393),(243,404),(224,366)],'#d32437',10)
  elif i==22:a=detail(0,3.7-1.3*e,374,702)
  else:
   a=photo(j).copy()
   if i==24:a=zoom(a,361,564,1.03+.28*e)
   d=ImageDraw.Draw(a,'RGBA');d.line((369,384,369,834),(255,255,255,145),2);d.line((124,680,600,680),(255,255,255,145),2)
 elif i in [26,27,28,34]:
  f=e if i==26 else 1
  a=scene(3,(.04+.18*u,1.12,2.05+1.68*f),(0,1.16,0),940,1)
  if i==28:sign(a,360,541,1.1+.1*u)
  else:
   sign(a,1100-576*f,588,.67)
   portrait(a,356-163*f,1074-208*f,2.42-1.19*f)
   if i==34:
    d=ImageDraw.Draw(a,'RGBA');d.rectangle((0,0,720,1280),outline=(20,17,26,185),width=63)
    for x in [128,592]:
     for y in [302,826]:d.line((x, y+55*(1 if y<500 else -1),x,y,x+54*(1 if x<360 else -1),y),'white',6)
    text(a,360,220,'●  REC',32,'#f44740',3)
 elif i in [29,30]:
  a=scene(3,(-.7+1.35*u,1.55,4.2-.9*e),(0,1.15,0),940,1.3)
  if i==29:
   person(a,3,t,4,-.59,0,mood='think',action='chin');sign(a,512,591,.7)
  else:
   for j in range(3):
    person(a,3,t,j+1,(j-1)*.95,-.16,mood='doubt',action='shrug')
    text(a,360+(j-1)*223,321+14*sin(t*5+j),'?',80,'white',6)
 elif i in [32,33]:
  a=scene(0,(.38-.72*e,1.31,2.79-.68*e if i==32 else 1.78-.19*e),(0,1.33 if i==32 else 1.44,0),920,2.6)
  person(a,0,t,0,mood='think' if i==32 else 'smile',action='phone',talk=i==33 and v>.48)
 else:
  a=scene(0,(-.24+.32*e,1.19,2.79-.84*e),(0,1.24,0),930,1.4);person(a,0,t,1,mood='smug' if u<.36 else 'panic',action='camera')
  a=Image.blend(a,Image.new('RGB',a.size,'white'),.93*max(0,1-abs(v-.62)/.13))
 a=ImageChops.multiply(a,shade());a=ImageEnhance.Color(a).enhance(1.11)
 if i in [3,4,5,12,13,14,18,23] and v<.094:a=Image.blend(a,Image.new('RGB',a.size,'#fff4dd'),.59*(1-v/.094))
 text(a,360,97,'F I C T I O N',19,'#fffcee',2)
 for st,en,txt in reversed(groups):
  if t>=st-.044:
   if t<en+.13:text(a,360,894,txt,48,'white',6)
   break
 return a
if __name__=='__main__':
 sheet=Image.new('RGB',(6*180,6*320))
 for i,(s,e) in enumerate(zip(cuts,cuts[1:])):sheet.paste(frame(s+.64*(e-s)).resize((180,320)),(i%6*180,i//6*320))
 sheet.save('output/Contact.jpg',quality=94)
