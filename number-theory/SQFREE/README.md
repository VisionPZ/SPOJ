# SQFREE - Square-free integers (SPOJ)

<https://www.spoj.com/problems/SQFREE/>

## Problem

Count positive integers at most n that no perfect square above 1 divides. T queries, n up to 10^14.

| item | bound |
|---|---|
| cases T | up to 100 |
| n | up to 10^14 |
| time limit | 2.177 s |
| memory limit | 1536 MB |

Sample input:

```
3
1
1000
100000000000000
```

Output:

```
1
608
60792710185947
```

## Idea

Inclusion-exclusion over square divisors gives Q(n) = sum over d <= isqrt(n) of mu(d) * floor(n/d^2), where mu is the Mobius function. A linear sieve builds mu up to isqrt(max n) once, together with its prefix sums (Mertens values). floor(n/d^2) stays constant across a range of d, so each query skips a whole block using two prefix sums and runs in O(n^(1/3)) blocks.

## Why It Works

1. Every integer m is a square-free part times a square: m = a * b^2 with b maximal, and m is square-free exactly when b = 1.
2. The sum of mu(d) over the square divisors d^2 of m is 1 for square-free m and 0 otherwise.
3. Summing that indicator over m <= n and swapping the order gives sum_d mu(d) * floor(n/d^2).
4. Inside a block floor(n/d^2) = q the last index is isqrt(n/q), so prefix sums of mu turn the block into one multiplication.
5. The linear sieve sets every composite from its smallest prime factor once, so mu and its prefix sums are exact up to isqrt(n).

## Code

```cpp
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
```

```cpp
        ll n=a[i],root=isqrt(n),z=0,d=1;
        while(d<=root){
            ll b=n/(d*d),r=isqrt(n/b);
            if(r>root)r=root;
            z+=b*(s[r]-s[d-1]);
            d=r+1;
        }
        printf("%lld\n",z);
```

```cpp
ll isqrt(ll x){
    if(x<=0)return 0;
    ll r=(ll)sqrt((long double)x);
    while((r+1)<=x/(r+1))++r;
    while(r>0&&r>x/r)--r;
    return r;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(isqrt(max n)) | O(isqrt(max n)) |
| per query | O(n^(1/3)) | O(1) |
| whole input | O(isqrt(max n) + T * max n^(1/3)) | O(isqrt(max n)) |
