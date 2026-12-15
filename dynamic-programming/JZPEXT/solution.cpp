#include<cstdio>
typedef long long l;
int g[2521],d[48],G[10][48],D[20];
l f[19][2520][48];
int main(){
 int i,j,k,n=0,t,m,r,q;
 l a,b;
 for(i=1;i<=2520;i++)if(2520%i==0)d[n]=i,g[i]=n++;
 for(i=0;i<48;i++)for(j=0;j<10;j++){
  int x=d[i],y=j;
  while(y){int z=x%y;x=y;y=z;}
  G[j][i]=g[j?d[i]/x*j:d[i]];
 }
 for(j=0;j<2520;j++)for(k=0;k<48;k++)f[0][j][k]=j%d[k]==0;
 for(i=1;i<19;i++)for(j=0;j<2520;j++)for(k=0;k<48;k++){
  l s=0;
  for(q=0;q<10;q++)s+=f[i-1][(j*10+q)%2520][G[q][k]];
  f[i][j][k]=s;
 }
 if(scanf("%d",&t)!=1)return 0;
 while(t--){
  if(scanf("%lld%lld",&a,&b)!=2)return 0;
  l s=0;
  for(int w=0;w<2;w++){
   l x=w?b:a-1,z=w?1:-1;
   m=r=0;q=0;
   while(x)D[m++]=x%10,x/=10;
   for(i=m-1;i>=0;i--){
    for(j=0;j<D[i];j++)s+=z*f[i][(r*10+j)%2520][G[j][q]];
    r=(r*10+D[i])%2520;q=G[D[i]][q];
   }
   if(r%d[q]==0)s+=z;
  }
  printf("%lld\n",s);
 }
}
