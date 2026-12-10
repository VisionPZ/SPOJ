#include<cstdio>
int parts[840],nephewCount,cdCount,partCount;
int main(){
while(~scanf("%d%d",&nephewCount,&cdCount)&&(nephewCount|cdCount)){
parts[0]=partCount=1;
while(cdCount--){
long long carry=0;
for(int i=0;i<partCount;i++){
carry+=1LL*parts[i]*nephewCount;
parts[i]=carry%1000000000;
carry/=1000000000;
}
if(carry)parts[partCount++]=carry;
}
printf("%d",parts[--partCount]);
while(partCount--)printf("%09d",parts[partCount]);
puts("");
}
}
