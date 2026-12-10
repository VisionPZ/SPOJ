#include <stdio.h>
int main(){int T,A;for(scanf("%d",&T);T--;){scanf("%d",&A);long long n=(long long)A*A+1,x=1,y=0,u=0;for(;x*x<=n;x++)if(n%x==0){long long z=n/x;if(!y||x+z<y+u)y=x,u=z;}printf("%lld\n",2LL*A+y+u);}}
