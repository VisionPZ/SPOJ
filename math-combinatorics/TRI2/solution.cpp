#include <cstdio>
const int lim=5000001,mod=1000000007;
struct{int prim,ans;}dp[lim];
int main(){
 for(int p=3;p<lim;++p){
  long long s=p+(p&1)*3,g=(dp[p].prim+(s*s+24)/48)%mod,w=2;
  dp[p].ans+=g;if(dp[p].ans>=mod)dp[p].ans-=mod;
  for(int m=p+p;m<lim;m+=p){
   if((dp[m].prim-=g)<0)dp[m].prim+=mod;
   dp[m].ans=(dp[m].ans+g*w)%mod;
   if((w+=w)>=mod)w-=mod;
  }
 }
 int len,tc=0;
 while(~scanf("%d",&len))printf("Case %d: %d\n",++tc,dp[len].ans);
}
