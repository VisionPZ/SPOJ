#include <cstdio>
#include <cmath>
int main(){int n;while(scanf("%d",&n)==1){int c=0;for(int a=0;2*a*a<=n;a++){int r=n-a*a,b=sqrt(r);while(b*b>r)b--;while((b+1)*(b+1)<=r)b++;if(b*b==r&&b>=a)c++;}printf("%d\n",c);}}
