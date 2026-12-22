#include<stdio.h>
int t,x,y,a,b,c,d,i,j,g[12][12]={{0,1}};
int main(){for(scanf("%d",&t);t--;printf("%d\n",g[x+1][y+1]))for(scanf("%d%d%d%d%d%d",&x,&y,&a,&b,&c,&d),i=0;i<=x;i++)for(j=0;j<=y;j++)g[i+1][j+1]=(i==a&&j==b)||(i==c&&j==d)?0:g[i][j+1]+g[i+1][j];}
