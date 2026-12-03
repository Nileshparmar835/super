from PIL import Image,ImageDraw,ImageFilter
from math import *
ink='#201b27';white='#fffaf0';gold='#ffbe38'
class Pen:
 def __init__(s,im,x,y,z,flip=1):s.d=ImageDraw.Draw(im);s.x=x;s.y=y;s.z=z;s.f=flip
 def p(s,x,y):return round(s.x+s.z*x*s.f),round(s.y+s.z*y)
 def e(s,x,y,a,b,c,w=0,o=ink):
  x,y=s.p(x,y);a,b=round(a*s.z),round(b*s.z);s.d.ellipse((x-a,y-b,x+a,y+b),c,o if w else None,max(1,round(w*s.z)))
 def l(s,P,c=ink,w=5):
  s.d.line([s.p(*p) for p in P],c,max(1,round(w*s.z)),joint='curve')
  for p in [P[0],P[-1]]:s.e(*p,w/2,w/2,c)
 def poly(s,P,c,w=4):
  s.d.polygon([s.p(*p) for p in P],c)
  if w:s.l(P+[P[0]],ink,w)
 def arc(s,x,y,r,h,a,b,c=ink,w=4):s.l([(x+r*cos(radians(i)),y+h*sin(radians(i))) for i in range(a,b+1,4)],c,w)
def shadow(im,x,y,w):
 a=Image.new('RGBA',(360,80));ImageDraw.Draw(a).ellipse((29,21,330,60),(21,19,45,122));a=a.filter(ImageFilter.GaussianBlur(9)).resize((int(w*2.4),int(w*.55)));im.paste(a,(int(x-a.width/2),int(y-a.height/2)),a)
def bee(p,x,y,k=1):
 b=Pen(p.d._image,*p.p(x,y),p.z*k)
 b.e(-6,-9,5,11,'#d3eff8',1.8);b.e(8,-11,10,7,'#edfbff',1.8)
 b.e(0,0,15,9,'#ffb51a',2);b.e(11,0,7,7,ink);b.e(13,-2,1.6,1.6,white)
 for u in [-8,0]:b.l([(u,-6),(u,6)],ink,3)
 b.l([(11,-6),(15,-12)],ink,1.6)
def camera(p,x,y):
 p.poly([(x-42,y-24),(x-21,y-24),(x-15,y-33),(x+12,y-33),(x+20,y-24),(x+42,y-24),(x+42,y+27),(x-42,y+27)],'#45414b',4)
 p.l([(x-39,y-16),(x+39,y-16)],'#bdbab2',8);p.e(x+4,y,23,23,ink);p.e(x+4,y,17,17,'#477690',3);p.e(x+4,y,11,11,'#18273c');p.e(x,y-5,5,4,'#aae9ff');p.e(x-31,y-7,4,4,'#ff4844')
def actor(im,x,y,z,t,who,mood='calm',action='',face=1,walk=0,talk=0,still=False):
 # 400-unit rig. Face moves independently from the torso.
 if still:t=1.31;walk=0
 p=Pen(im,x,y,z,face);lady=who==0;press=who==4
 hair=['#492532','#412528','#e4912d','#33293a','#392333'][who]
 cloth=['#ffbe27','#2b617e','#963a3c','#446354','#8c5239'][who];edge=['#da7918','#173954','#581d34','#244039','#593438'][who]
 cycle=sin(t*12);bob=walk*abs(cycle)*8+sin(4*t)*2.6
 for k in [-1,1]:
  f=k*cycle*walk;xx=k*17+f*39;yy=-5-max(0,k*cos(12*t))*walk*26
  p.l([(k*18,-127-bob),(k*17+f*21+walk*8,-66),(xx,yy)],ink,6)
  p.e(xx+4,yy,10,5,ink)
 p.y-=z*bob
 if lady:p.e(-17,-273,83,98,hair,5);p.e(-51,-241,54,53,hair,5)
 # coat, seams and lapels
 p.e(0,-180,49,77,edge,5);p.e(0,-181,44,69,cloth)
 p.poly([(-42,-197),(-43,-129),(-27,-113),(31,-113),(47,-128),(41,-202)],cloth,0)
 p.l([(-43,-189),(-45,-130),(-35,-115),(-25,-111),(29,-111),(43,-123),(46,-143),(43,-189)],ink,5)
 p.l([(-37,-136),(-20,-130),(38,-134)],edge,3)
 p.poly([(-26,-231),(0,-181),(27,-231)],white,3)
 p.l([(0,-183),(0,-114)],edge,3)
 for u in [-1,1]:
  p.poly([(u*26,-224),(u*35,-200),(u*23,-198),(u*30,-185),(0,-164)],cloth,2)
 for v in [-166,-149,-132]:p.e(8,v,4.1,4.1,ink);p.e(7,v-1,1.4,1.4,'#f5c587')
 if lady:
  p.l([(-29,-223),(-18,-212),(30,-216)],ink,20);p.l([(-29,-223),(-18,-212),(30,-216)],'#b7313d',14)
 if press:
  p.l([(0,-211),(2,-178)],'#92343f',9);p.poly([(-41,-185),(-7,-181),(-8,-163),(-42,-166)],white,2)
  p.l([(-35,-178),(-14,-176)],ink,2)
 # Head and animated facial poses
 p.x+=z*face*(4*sin(t*3)+3);p.y+=z*(2*cos(t*4)+(7 if mood=='doubt' else 0))
 p.e(0,-290,76,75,'#e0cabb',5);p.e(1,-293,70,68,'#fff8e9')
 if lady:
  p.e(-55,-351,37,35,hair,4);p.poly([(-73,-288),(-79,-321),(-67,-348),(-45,-363),(-14,-371),(18,-368),(50,-354),(69,-332),(75,-295),(53,-315),(32,-338),(13,-319),(-15,-307),(-43,-305),(-57,-277),(-64,-254)],hair,4)
  p.arc(-1,-304,67,54,202,270,'#8f4a42',4);p.e(-63,-264,7,8,gold,2)
 elif who==2:
  for j in range(9):p.e(-67+j*16,-326-25*sin(pi*j/8),16,19,hair,3)
 elif who==3:
  p.arc(0,-296,72,62,190,350,hair,16);p.arc(10,-262,40,32,8,172,hair,16)
 else:
  p.poly([(-70,-289),(-80,-337),(-54,-333),(-64,-362),(-26,-354),(4,-379),(22,-356),(61,-359),(74,-324),(63,-308),(45,-330),(33,-311),(15,-329),(-21,-312),(-38,-320)],hair,4)
 if press:
  p.poly([(-62,-334),(-53,-381),(-28,-389),(19,-381),(56,-385),(66,-336)],'#a76c40',4)
  p.l([(-59,-350),(64,-350)],'#48303a',14);p.e(6,-335,91,9,'#c78b55',4);p.poly([(20,-346),(24,-375),(54,-370),(49,-343)],white,2);p.l([(29,-359),(43,-357)],ink,3)
 for u in [-1,1]:
  X=9+u*28;Y=-284
  if mood in ['surprise','panic','idea']:p.e(X,Y,16,18,'#fffefa',2)
  if press or who==2:p.e(X,Y,24,24,None,3)
  if (t+.31*who)%2.62<.105 or mood=='laugh':p.arc(X,Y+4,10,7,194,350,ink,4)
  elif mood=='smug':p.arc(X,Y-4,10,8,10,170,ink,4)
  else:
   p.e(X+(4 if mood!='think' else -3),Y+(6 if mood=='think' else 1),4.7,7 if mood!='doubt' else 4.8,ink)
   if lady:p.l([(X-2,Y-4),(X-7,Y-8)],ink,2.5)
  h=-305-(9 if mood in ['surprise','panic','idea'] else 0)-(10 if mood=='doubt' and u==1 else 0)
  if press:h-=6
  k={'doubt':5,'panic':-6,'angry':8,'smug':4,'think':4}.get(mood,-2)
  p.l([(X-11,h-u*k),(X+10,h+u*k)],ink,4)
  if lady:p.e(X+u*11,-265,10,4,'#ffbbad')
 if press or who==2:p.l([(-4,-286),(13,-286)],ink,3)
 if talk and sin(t*30)>.0:p.e(10,-248,12,5+6*abs(sin(t*20)),ink);p.e(10,-244,7,3,'#d95352')
 elif mood in ['surprise','panic']:p.e(10,-247,7,10,ink)
 elif mood in ['think','angry','doubt']:p.arc(10,-239,15,9,201,338,ink,4)
 elif mood=='calm':p.l([(2,-248),(18,-248)],ink,3)
 else:p.arc(10,-258,20,14,18,164,ink,4)
 if who==1:
  for u in [-1,1]:p.e(10+u*11,-260,14,5,hair,1)
 if mood=='panic':p.e(61,-288,6,11,'#74cde8',2)
 p.x=x
 for u in [-1,1]:
  el=(u*59,-160+u*cycle*walk*10);hand=(u*58+u*walk*32*cycle,-110+8*cos(t*5))
  if action=='phone' and u==1:el=(91,-185);hand=(75,-261)
  if action=='point' and u==1:el=(75,-189);hand=(119,-229+8*sin(6*t))
  if action=='shrug':el=(u*72,-166);hand=(u*109,-211+sin(7*t)*7)
  if action=='camera':el=(u*69,-167);hand=(u*40,-235)
  if action=='chin' and u==1:el=(71,-169);hand=(24,-226)
  if action=='pocket' and u==1:el=(78,-162);hand=(38,-142)
  if action=='wave' and u==1:el=(85,-207);hand=(99+15*sin(t*10),-268)
  p.l([(u*38,-205),el,hand],ink,6)
  if lady:
   p.l([(u*39,-201),el],ink,25);p.l([(u*39,-201),el],cloth,18)
   if u==1:bee(p,62,-178,.62)
  if action=='phone' and u==1:p.l([(78,-291),(72,-242)],ink,21);p.l([(78,-288),(74,-252)],'#556e86',13)
  p.e(*hand,6.4,7,ink)
 if action=='camera':camera(p,0,-238)
