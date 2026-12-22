#include<cmath>
#include<cstdio>
int main(){int t,m,n,j,k;long double p=acosl(-1),r,a,b;for(scanf("%d",&t);t--;printf("%.0Lf\n",m*n&1?0:r))for(scanf("%d%d",&m,&n),r=j=1;j*2<=m+1;j++)for(k=1;k*2<=n+1;k++)a=cosl(p*j/(m+1)),b=cosl(p*k/(n+1)),r*=4*(a*a+b*b);}
