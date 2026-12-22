#include <cstdio>
unsigned a[64];
char f[1024],ib[1<<16],ob[1<<16];
int ok(int n){
while(n&&f[n-1]==48)--n;
if(!n)return 1;
int m=0;
for(int i=n;i>0;i-=9){
unsigned v=0;
for(int j=i>9?i-9:0;j<i;++j)v=v*10+f[j]-48;
a[m++]=v;
}
while(n){
int s=n<9?n:9,k=s;
unsigned d=1;
while(k--)d*=5;
if(a[0]%d)return 0;
unsigned long long r=0;
for(int i=m-1;i>=0;--i)r=r*1000000000ULL+a[i],a[i]=r/d,r%=d;
while(m&&!a[m-1])--m;
n-=s;
}
return 1;
}
int main(){
int dot=0,tok=0,len=0,out=0;
size_t got;
while((got=fread(ib,1,1<<16,stdin)))
for(size_t i=0;i<got;++i){
unsigned char c=ib[i];
if(c<33){
if(tok)ob[out++]=ok(len)+48,ob[out++]=10,dot=tok=len=0;
if(out>65530)fwrite(ob,1,out,stdout),out=0;
}else{
tok=1;
if(c==46)dot=1;
else if(dot&&c>47&&c<58)f[len++]=c;
}
}
if(tok)ob[out++]=ok(len)+48,ob[out++]=10;
if(out)fwrite(ob,1,out,stdout);
}
