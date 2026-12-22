#include<cstdio>
int main(){int t,k,a,b;for(scanf("%d",&t);t--;){scanf("%d%d%d",&k,&a,&b);while(a!=b){if(a>b)a=(a-2)/k+1;else b=(b-2)/k+1;}printf("%d\n",a);}}
