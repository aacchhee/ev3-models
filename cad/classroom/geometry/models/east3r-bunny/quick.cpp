// Orthographic rendering for the step drawings. Two samples per axis.
// Face colours, lighting and edge weights follow the set variant drawings.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct V {float x,y,z; V operator-(V a) const{return {x-a.x,y-a.y,z-a.z};}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V operator*(float s)const{return {x*s,y*s,z*s};}
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
};
struct Shade {V normal,rgb;int item;bool recent,outline;};
extern "C" void paint(int w,int h,int n,V *tri,int *owner,int *color,int *fresh,V *pal,
                      float x0,float y0,float scale,int ss,float *depth,unsigned char *mask,
                      unsigned char *recent,V *rgb){
 vector<int> who(w*h,-1); vector<Shade> info(n);
 fill(depth,depth+w*h,-1e9f);
 for(int i=0;i<n;++i){
  V a=tri[3*i],b=tri[3*i+1],c=tri[3*i+2];
  V normal=(b-a).cross(c-a);
  if(abs(normal.z)<1e-9f)continue;
  auto project=[&](V p){return V{(p.x-x0)*scale-.5f,(p.y-y0)*scale-.5f,p.z};};
  a=project(a);b=project(b);c=project(c);
  int l=max(0,(int)ceil(min({a.x,b.x,c.x}))),r=min(w-1,(int)floor(max({a.x,b.x,c.x})));
  int t=max(0,(int)ceil(min({a.y,b.y,c.y}))),u=min(h-1,(int)floor(max({a.y,b.y,c.y})));
  if(l>r||t>u)continue;
  V e=b-a,f=c-a;
  double det=(double)e.x*f.y-(double)e.y*f.x;
  if(abs(det)<1e-9)continue;
  bool shown=false;
  for(int y=t;y<=u;y++)for(int x=l;x<=r;x++){
   double i1=((x-a.x)*f.y-(y-a.y)*f.x)/det;
   double i2=((y-a.y)*e.x-(x-a.x)*e.y)/det;
   if(i1<-.00001||i2<-.00001||i1+i2>1.00001)continue;
   float z=a.z+e.z*i1+f.z*i2;int p=y*w+x;
   if(z>depth[p]){who[p]=i;depth[p]=z;shown=true;}
  }
  if(!shown)continue;
  normal=normal*((normal.z<0?-1.f:1.f)/sqrt(normal.dot(normal)));
  V lamp={-.45f,-.82f,.65f};
  float light=.74f+.3f*max(0.f,normal.dot(lamp)/sqrt(lamp.dot(lamp)))+.11f*normal.z-.085f*normal.y-.055f*normal.x;
  int k=color[i]; V tint=pal[k]*light;
  tint={min(tint.x,250.f),min(tint.y,250.f),min(tint.z,250.f)};
  bool bright=fresh[owner[i]];
  if(!bright){float g=.11f*(tint.x+tint.y+tint.z);tint={156+g,163+g,171+g};}
  info[i]={normal,tint,owner[i],bright,bright&&(k==15||k==71||k==7||k==151||k==135||k==179||k==383||k==494)};
 }
 int rad=max(2,(int)round(1.6*ss));
 vector<unsigned char> border(w*h);
 for(int p=0;p<w*h;p++){
  int i=who[p]; if(i<0||!info[i].outline)continue;
  int x=p%w,y=p/w;
  bool inside=x>0&&x+1<w&&y>0&&y+1<h;
  if(inside&&who[p-1]==i&&who[p+1]==i&&who[p+w]==i&&who[p-w]==i)continue;
  for(int dy=-rad;dy<=rad;dy++)for(int dx=-rad;dx<=rad;dx++){
   if(dx*dx+dy*dy>rad*rad||x+dx<0||x+dx>=w||y+dy<0||y+dy>=h)continue;
   int q=p+dy*w+dx;
   if(who[q]<0||(info[who[q]].item!=info[i].item&&depth[p]>depth[q]-1))border[q]=1;
  }
 }
 for(int p=0;p<w*h;p++){
  int i=who[p];V result={255,255,255};
  mask[p]=i>=0;recent[p]=i>=0&&info[i].recent;
  if(border[p]) result={38,50,60};
  else if(i>=0){
   auto &s=info[i];float edge=0;
   for(int q:{p-1,p+1,p-w,p+w}){
    if(q<0||q>=w*h||who[q]<0||depth[p]-depth[q]>3){edge=.8f;break;}
    if(who[q]==i)continue;
    auto &b=info[who[q]];
    if(s.item!=b.item)edge=max(.55f,edge);
    if(abs(depth[p]-depth[q])<3&&s.normal.dot(b.normal)<.72f)edge=max(.42f,edge);
   }
   V ink=!s.recent?V{112,124,136}:(s.rgb.x+s.rgb.y+s.rgb.z<225?V{125,138,150}:V{38,50,60});
   result=s.rgb*(1-edge)+ink*edge;
  }
  int j=(p/w/ss)*(w/ss)+(p%w)/ss;
  rgb[j]=rgb[j]+result*(1.f/(ss*ss));
 }
}
