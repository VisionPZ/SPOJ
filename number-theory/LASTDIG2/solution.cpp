#include <cstdio>
int main(){int t;if(scanf("%d",&t)!=1)return 0;while(t--){char a[1002];unsigned long long b;if(scanf("%1001s %llu",a,&b)!=2)return 0;int d=a[0]-'0';for(int i=1;a[i];i++)d=a[i]-'0';int e=(int)(b%4);if(b&&!e)e=4;int r=1;while(e--)r=r*d%10;printf("%d\n",r);}return 0;}
