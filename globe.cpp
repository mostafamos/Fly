#include <cmath>
#include <algorithm>
using namespace std;
struct Node{float x,y,h;};
extern "C" void draw(unsigned char* tex,unsigned char* im,double *m){
 Node a[2][181];
 for(int j=0;j<=320;j++){
 for(int i=0;i<=180;i++){
 double x=(6*i-540)/1500.,y=(960-6*j)/1500.,q=1+x*x+y*y,b=0,d[3];
 for(int k=0;k<3;k++){d[k]=m[3+k]*x+m[6+k]*y+m[9+k];b-=m[k]*d[k];}
 double h=b*b-q*m[12],t=(b-sqrt(max(0.,h)))/q;
 for(int k=0;k<3;k++)d[k]=m[k]+t*d[k];
 a[j%2][i]={float(5400+3437.74677*atan2(d[1],d[0])),float(5400-3437.74677*asin(clamp(d[2],-1.,1.))),float(h/q)};
 }
 if(!j)continue;
 for(int v=0;v<6;v++)for(int i=0;i<180;i++){
 Node l=a[1-j%2][i],r=a[1-j%2][i+1],s=a[j%2][i],u=a[j%2][i+1];
 float f=v/6.f;
 #define STEP(k) float k=l.k+f*(s.k-l.k),d##k=(r.k+f*(u.k-r.k)-k)/6;
 STEP(x) STEP(y) STEP(h)
 for(int z=0;z<6;z++,x+=dx,y+=dy,h+=dh){
 if(h<0){float g=1/(1-25*h);*im++=28+227*g;*im++=12+151*g*g;*im++=5+84*g*g;continue;}
 int X=clamp(int(x),0,21598),Y=clamp(int(y),0,10798);float p=x-X,w=y-Y;
 auto T=tex+3*(21600*Y+X);
 float haze=.89f/(1+48*h);
 for(int k=0;k<3;k++,T++){
 float A=T[0]+p*(T[3]-T[0]),B=T[64800]+p*(T[64803]-T[64800]);
 *im++=(A+w*(B-A))*(1-haze)+haze*(k==0?255:k==1?166:80);
 }
 }
 }
 }
}
