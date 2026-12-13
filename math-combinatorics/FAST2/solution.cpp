#include <cstdio>
using I=unsigned __int128;
I m,p[502];
char s[502][36];
int main(){
 m=((I)1<<110)-(1ull<<56)-1;
 p[0]=1;
 for(int n=0;n<501;n++){
  I v=p[n+1]=p[n]*2%m;
  v=(v+m-1)%m;
  int k=35;
  do s[n][--k]='0'+(int)(v%10); while(v/=10);
  s[n][0]=k;
 }
 int t;
 if(scanf("%d",&t)!=1)return 0;
 while(t--){
  int n;
  if(scanf("%d",&n)!=1)return 0;
  puts(s[n]+s[n][0]);
 }
}
