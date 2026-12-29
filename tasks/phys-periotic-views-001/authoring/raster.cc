// Bounds of the intersections of rays (column,row,t) with a triangle soup.
#include <algorithm>
#include <cmath>
using namespace std;
extern "C" void bounds(const double *v,int n,int w,int h,double *lo,double *hi){
for(int i=0;i<n;++i,v+=9){
 double x=v[0],y=v[1],z=v[2],dx=v[3]-x,dy=v[4]-y,dz=v[5]-z,ex=v[6]-x,ey=v[7]-y,ez=v[8]-z;
 double det=dx*ey-dy*ex;
 if(abs(det)<1e-11) continue;
 int x1=max(0,(int)ceil(min({x,v[3],v[6]}))),x2=min(w-1,(int)floor(max({x,v[3],v[6]})));
 int y1=max(0,(int)ceil(min({y,v[4],v[7]}))),y2=min(h-1,(int)floor(max({y,v[4],v[7]})));
 for(int j=y1;j<=y2;j++) for(int k=x1;k<=x2;k++){
  double a=((k-x)*ey-(j-y)*ex)/det,b=((j-y)*dx-(k-x)*dy)/det;
  if(min({a,b,1-a-b})>=-1e-10){
   int p=j*w+k;double d=z+a*dz+b*ez;lo[p]=min(lo[p],d);hi[p]=max(hi[p],d);
  }
 }
}}
