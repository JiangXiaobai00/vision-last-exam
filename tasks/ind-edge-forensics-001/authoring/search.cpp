#include<bits/stdc++.h>
using namespace std;
using U=unsigned long long;
const int L=103;
struct Bits{U v[L];};
Bits m[22][8][3];
Bits bg1,bg2;
int c[]={0,0,1,1,2,0,0,3,0,0,1,0,1,0,0,0,2,1,3,0,1,0};
struct Layout{int t[22],g[22];};
int countB(Bits& a,Bits& b){int r=0;for(int j=0;j<L;j++)r+=__builtin_popcountll(a.v[j]&b.v[j]);return r;}
double score(Layout& l,int n,bool verbose=false){
 Bits total[4]={};double cost=0,worst=0;
 for(int i=0;i<22;i++){auto &a=total[l.g[i]],&b=m[i][l.t[i]][0];for(int j=0;j<L;j++)a.v[j]|=b.v[j];}
 for(int i=0;i<22;i++){
 auto &a=total[l.g[i]];
 for(int j=1;j<3;j++){
 auto &b=m[i][l.t[i]][j];int den=countB(b,b);
 if(den){double gap=1.*countB(a,b)/den;worst=max(worst,gap);cost+=gap+gap*gap*14;if(verbose)cerr<<i+1<<"/"<<j<<" "<<round(100-100*gap)<<"  ";}}
 }
 cost+=worst*60;
 for(int j=0;j<n;j++){double lost=countB(total[j],total[j])/6561.;double center=countB(total[j],bg1)*1./countB(bg1,bg1);
 double middle=countB(total[j],bg2)*1./countB(bg2,bg2);
 cost+=(lost*52+center*65+middle*60+max(0.,center-.40)*80+max(0.,middle-.40)*80)/n;if(verbose)cerr<<"lost: "<<lost<<" ";}
 if(verbose)cerr<<endl;
 return cost;
}
int main(int argc,char**argv){
 ifstream in("masks.bin",ios::binary);in.read((char*)m,sizeof(m));assert(in.good());
 in.read((char*)&bg1,sizeof(bg1));in.read((char*)&bg2,sizeof(bg2));
 int n=atoi(argv[1]);mt19937 rng(76142+atoi(argv[2]));Layout best;double high=1e9;
 for(int iter=0;iter<10;iter++){
 Layout l;int d[4]={0,2,0,2};
 for(int i=0;i<22;i++){l.g[i]=d[c[i]]++%n;l.t[i]=rng()%8;}
 double val=score(l,n);
 for(int j=0;j<11000;j++){
 int i=rng()%22;auto k=l;
 if(n>=2&&rng()%3==0){int h=rng()%22;while((c[h]!=c[i]&&!(c[h]>=2&&c[i]>=2))||k.g[h]==k.g[i])h=rng()%22;swap(k.g[h],k.g[i]);if(rng()%2)k.t[h]=rng()%8;}
 k.t[i]=rng()%8;
 double t=2.2*exp(-6.5*j/11000),p=score(k,n);
 if(p<val||rng()/4294967296.<exp((val-p)/t)){l=k;val=p;}
 if(val<high){best=l;high=val;}
 }}
 score(best,n,true);
 cout<<"[";for(int j=0;j<22;j++)cout<<(j?",":"")<<"["<<best.g[j]<<","<<best.t[j]<<"]";cout<<"]"<<endl;
}
