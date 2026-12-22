#include<cstdio>
long long H[1<<19],T[1000],s,k,x,y,i,r;
int C[1<<19],P[1<<20],h;char O[1<<24],*q=O;
int main(){scanf("%lld%lld",&x,&y);
for(;r<1e3;r++)T[r]=(1LL<<r/100*4)+(1LL<<r/10%10*4)+(1LL<<r%10*4);
for(r=10;r<1e6;r++){for(s=r*r,k=0;s>999;s/=1000)k+=T[s%1000];k+=T[s]-(s<10)-(s<100);for(h=k*0x9e3779b97f4a7ULL>>45;H[h]&&H[h]!=k;h=(h+1)&524287);H[h]=k;C[h]++;P[r]=h;}
for(r=10;r<1e6;r++)if(C[P[r]]>1&&++i>=x){if(i>y)break;q+=sprintf(q,"%lld\n",r*r);}
fwrite(O,1,q-O,stdout);}
