#include <cstdio>
#include <cmath>
#include <vector>
using namespace std;
typedef long long ll;
ll isqrt(ll x){
    if(x<=0)return 0;
    ll r=(ll)sqrt((long double)x);
    while((r+1)<=x/(r+1))++r;
    while(r>0&&r>x/r)--r;
    return r;
}
int main(){
    int t=0;
    if(scanf("%d",&t)!=1)return 1;
    vector<ll> a(t);
    ll h=0;
    for(int i=0;i<t;++i){
        if(scanf("%lld",&a[i])!=1)return 1;
        if(a[i]>h)h=a[i];
    }
    int L=(int)isqrt(h);
    vector<int> m(L+1,0),s(L+1,0),p;
    vector<char> c(L+1,0);
    if(L>=1){
        m[1]=1;
        for(int i=2;i<=L;++i){
            if(!c[i]){p.push_back(i);m[i]=-1;}
            for(int j:p){
                ll v=(ll)i*j;
                if(v>L)break;
                c[v]=1;
                if(i%j==0){m[v]=0;break;}
                m[v]=-m[i];
            }
        }
        for(int i=1;i<=L;++i)s[i]=s[i-1]+m[i];
    }
    for(int i=0;i<t;++i){
        ll n=a[i],root=isqrt(n),z=0,d=1;
        while(d<=root){
            ll b=n/(d*d),r=isqrt(n/b);
            if(r>root)r=root;
            z+=b*(s[r]-s[d-1]);
            d=r+1;
        }
        printf("%lld\n",z);
    }
}
