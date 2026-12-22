#include<iostream>
using namespace std;
using L=long long;
L f(L n,L d,L p=1){return p>n?0:(n/p+9-d)/10*p+(n/p%10==d)*(n%p+1)+f(n,d,p*10);}
int main(){L a,b,d;while(cin>>a>>b&&a)for(d=0;d++<9;)cout<<f(max(a,b),d)-f(min(a,b)-1,d)<<" \n"[d>8];}
