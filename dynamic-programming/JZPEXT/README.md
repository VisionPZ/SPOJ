# JZPEXT - Beautiful numbers (SPOJ)

<https://www.spoj.com/problems/JZPEXT/>

## Problem

Count the integers n in [l, r] that are divisible by every non-zero digit of n.

| item | bound |
|---|---|
| cases t | up to 25000 |
| l, r | 1 to 10^18 |

Sample:

```
1
1 100
```

Output:

```
33
```

## Idea

A number is beautiful exactly when it is divisible by the lcm of its non-zero digits, and every such lcm divides 2520. A digit DP therefore only needs the prefix remainder modulo 2520 and the lcm of the prefix digits, one of the 48 divisors of 2520. `f[len][rem][l]` counts the suffixes of length `len` that complete a prefix with remainder `rem` and lcm index `l` into a beautiful number. A query is answered by walking the digits of the bound from the top: below each digit every free suffix is read from `f`, and the tight path continues. Then `[l, r]` is `count(r) - count(l - 1)`.

## Why It Works

1. A zero digit never changes the lcm, so the lcm of all digits equals the lcm of the non-zero ones, and lcm(1..9) = 2520.
2. The base layer accepts a remainder only when it is divisible by the current lcm; appending a digit updates remainder as `rem*10 + d` mod 2520 and lcm as `lcm(l, d)`, so every suffix is counted exactly once with the correct final condition.
3. `count(x)` splits [0, x] by the first position where a number goes below x: each such block is a free suffix counted by `f`, and the remaining tight path adds x itself.
4. Both `count(r)` and `count(l - 1)` include 0, so the subtraction cancels it and leaves exactly [l, r].

| term | meaning |
|---|---|
| `rem` | prefix value modulo 2520 |
| `l` | index of the lcm of the prefix digits among the 48 divisors |

## Code

```cpp
 for(i=1;i<19;i++)for(j=0;j<2520;j++)for(k=0;k<48;k++){
  l s=0;
  for(q=0;q<10;q++)s+=f[i-1][(j*10+q)%2520][G[q][k]];
  f[i][j][k]=s;
 }
```

```cpp
   for(i=m-1;i>=0;i--){
    for(j=0;j<D[i];j++)s+=z*f[i][(r*10+j)%2520][G[j][q]];
    r=(r*10+D[i])%2520;q=G[D[i]][q];
   }
   if(r%d[q]==0)s+=z;
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(19 * 2520 * 48 * 10) | O(19 * 2520 * 48) |
| per query | O(19 * 10) | O(1) |

| measure | Big O |
|---|---|
| time | O(19 * 2520 * 48 * 10 + t * 19 * 10) |
| space | O(19 * 2520 * 48) |
