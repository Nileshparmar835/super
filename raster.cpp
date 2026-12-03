#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
using namespace std;
struct V {float x,y,z,u,v;
V mix(V b,float t){return {x+(b.x-x)*t,y+(b.y-y)*t,z+(b.z-z)*t,u+(b.u-u)*t,v+(b.v-v)*t};}};
#ifdef _WIN32
#define EXPORT extern "C" __declspec(dllexport)
#else
#define EXPORT extern "C"
#endif
EXPORT void paint(unsigned char*out,int w,int h,float*f,int count,float*cam,unsigned char**tex,int*size,float fog){
 vector<float> zbuf(w*h,0);
 auto trans=[&](float*p,float u,float v){float x=p[0]-cam[0],y=p[1]-cam[1],z=p[2]-cam[2];return V{x*cam[3]+y*cam[4]+z*cam[5],x*cam[6]+y*cam[7]+z*cam[8],x*cam[9]+y*cam[10]+z*cam[11],u,v};};
 for(int i=0;i<count;i++,f+=16){
  V a[6]={trans(f,0,0),trans(f+3,f[14],0),trans(f+6,f[14],f[15]),trans(f+9,0,f[15])},b[8];int n=0;
  for(int k=0;k<4;k++){V p=a[k],q=a[(k+1)%4];if(p.z>=.16f)b[n++]=p;if((p.z<.16f)!=(q.z<.16f))b[n++]=p.mix(q,(.16f-p.z)/(q.z-p.z));}
  if(n<3)continue;
  int id=f[12],tw=size[id*2],th=size[id*2+1];auto src=tex[id];
  for(int k=0;k<n;k++){V &p=b[k];p.z=1/p.z;p.x=w*.5f+cam[12]*p.x*p.z;p.y=h*.5f-cam[12]*p.y*p.z;p.u*=p.z*tw;p.v*=p.z*th;}
  for(int k=2;k<n;k++){
   V A=b[0],B=b[k-1],C=b[k];float ax=B.x-A.x,ay=B.y-A.y,bx=C.x-A.x,by=C.y-A.y,det=ax*by-bx*ay;
   if(abs(det)<.001)continue;
   int x0=max(0,(int)floor(min({A.x,B.x,C.x}))),x1=min(w-1,(int)ceil(max({A.x,B.x,C.x}))),y0=max(0,(int)floor(min({A.y,B.y,C.y}))),y1=min(h-1,(int)ceil(max({A.y,B.y,C.y})));
   if(x1<x0||y1<y0)continue;
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
    float dx=x+.5f-A.x,dy=y+.5f-A.y,r=(dx*by-dy*bx)/det,s=(dy*ax-dx*ay)/det,t=1-r-s;
    if(min({r,s,t})<-.00001f)continue;
    float iz=A.z*t+B.z*r+C.z*s;int j=y*w+x;if(iz<=zbuf[j])continue;
    float z=1/iz;int u=int((A.u*t+B.u*r+C.u*s)*z)&(tw-1),v=int((A.v*t+B.v*r+C.v*s)*z)&(th-1);
    auto pix=src+(v*tw+u)*4;if(pix[3]<128)continue;
    zbuf[j]=iz;float mist=min(.9f,max(0.f,(z-3)*fog));
    for(int c=0;c<3;c++)out[3*j+c]=min(255.f,pix[c]*f[13]*(1-mist)+cam[13+c]*mist);
   }
  }
 }
}
